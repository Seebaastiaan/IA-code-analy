"""
Jobs de análisis. El paso 1 (clonar) es REAL: descarga el repo con git, usando el token de GitHub del
usuario si lo tiene. Después corren Ruff, Bandit y Radon sobre el clon (app.analysis.pipeline) y, en el
sandbox (app.analysis.sandbox, SANDBOX=wsl|docker), el entorno, las dependencias, pip-audit, pytest y
coverage; sin sandbox esos pasos se simulan. Los analizadores que el usuario no eligió no corren. La
terminal del usuario avanza por WebSocket con cada paso y al final se guarda el reporte con sus hallazgos.

Persistencia (tabla `jobs`): el proceso que corre un job guarda su estado con cada evento y renueva un
latido (`heartbeat`). Así:
- GET /api/jobs/{id} y el WebSocket funcionan desde cualquier worker (el que no lo corre lee la tabla).
- Un job "running" sin latido reciente se interrumpió (reinicio del servidor): se muestra como error y se
  puede reintentar (desde el clonado).
- Cancelar desde otro worker marca el job; el que lo corre lo ve en su latido y lo detiene.
"""

import asyncio
import json
import logging
import random
import secrets
import sqlite3
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import UTC, datetime

from cryptography.fernet import Fernet

from app.analyses.analyzers import AnalyzerError
from app.analyses.reglas_store import RulesStore
from app.analyses.store import AnalysisStore
from app.analyses.views import report_scores
from app.analyses.workspace import Workspace
from app.analysis import fake, languages, pipeline, sandbox
from app.analysis.clone import CloneError, Cloner, clone_dir, remove_tree
from app.assistant.index import index_for_job
from app.config import Settings
from app.db import connect, session
from app.github.store import GithubAccountStore

log = logging.getLogger(__name__)
# Igual que app.projects.reglas_auto.PROPOSAL (no se importa arriba: reglas_auto importa la app entera)
PROPOSAL_TASK = "propuesta"
# "Indexando para el asistente" en fake.JOB_STEPS
INDEX_STEP = 11
# Cada cuánto el proceso que corre un job renueva su latido y revisa si lo cancelaron desde otro worker
HEARTBEAT_S = 5.0
# Sin latido por más de esto, el job se considera interrumpido
STALE_S = 30.0
# Cada cuánto el WebSocket de un job que corre en otro worker lee su estado
REMOTE_POLL_S = 0.5

INTERRUPTED = {
    "title": "El análisis se interrumpió",
    "detail": "El servidor se reinició mientras corría el análisis.",
    "hint": "Reintenta: el análisis empieza de nuevo desde el clonado.",
}


def now_iso() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


@dataclass
class Job:
    id: str
    user_id: str
    team_id: str
    repo_id: str
    url: str
    name: str
    branch: str
    seed: int
    cat: dict
    db_path: str
    # Correr pytest, coverage y pip-audit en el sandbox (si SANDBOX lo permite); False = simularlos
    sandbox: bool = True
    analyzers: list[str] = field(default_factory=lambda: list(pipeline.ALL_ANALYZERS))
    index: bool = True
    # Inicio del análisis (time.monotonic) para la duración que muestra el reporte
    started: float = field(default_factory=time.monotonic)
    step: int = 0
    total: int = len(fake.JOB_STEPS)
    status: str = "running"
    logs: list[str] = field(default_factory=list)
    error: dict | None = None
    commit: str | None = None
    report_id: str | None = None
    # Evento "done" ({num, score}) para quien siga el job desde otro worker
    done: dict | None = None
    # Lenguajes del repo (al clonar); el reporte los muestra
    repo_languages: list[languages.Language] = field(default_factory=list)
    # Archivos guardados en la app que se volvieron a aplicar al clonar (app.editor.cambios); el reporte los muestra
    app_changes: list[str] = field(default_factory=list)
    # Resultado de los analizadores; se calcula una vez (un reintento lo reutiliza). No se guarda en la tabla.
    result: pipeline.PipelineResult | None = None
    listeners: set[asyncio.Queue] = field(default_factory=set)
    task: asyncio.Task | None = None
    heartbeat: asyncio.Task | None = None

    @property
    def options(self) -> dict:
        return {"sandbox": self.sandbox, "analyzers": self.analyzers, "index": self.index}

    def public(self) -> dict:
        return {
            "id": self.id, "url": self.url, "name": self.name, "branch": self.branch, "step": self.step, "total": self.total,
            "status": self.status, "logs": list(self.logs), "error": self.error, "repo_id": self.repo_id, "report_id": self.report_id,
        }


def _from_row(row: sqlite3.Row, db_path: str) -> Job:
    opts = json.loads(row["options"])
    return Job(
        id=row["id"], user_id=row["user_id"], team_id=row["team_id"], repo_id=row["repo_id"], url=row["url"], name=row["name"],
        branch=row["branch"], seed=row["seed"], cat=json.loads(row["cat"]), db_path=db_path,
        sandbox=opts.get("sandbox", True), analyzers=opts.get("analyzers") or list(pipeline.ALL_ANALYZERS), index=opts.get("index", True),
        step=row["step"], total=row["total"], status=row["status"], logs=json.loads(row["logs"]),
        error=json.loads(row["error"]) if row["error"] else None, commit=row["commit_sha"], report_id=row["report_id"],
        done=json.loads(row["done"]) if row["done"] else None,
    )


def _stale(row: sqlite3.Row) -> bool:
    return row["status"] == "running" and time.time() - row["heartbeat"] > STALE_S


class JobManager:
    def __init__(self, cloner: Cloner | None = None) -> None:
        # Jobs que corre ESTE proceso
        self._jobs: dict[str, Job] = {}
        self.cloner = cloner or Cloner()
        # Una conexión por base de datos para guardar el progreso (solo desde el hilo del event loop)
        self._conns: dict[str, sqlite3.Connection] = {}

    def _conn(self, db_path: str) -> sqlite3.Connection:
        if db_path not in self._conns:
            self._conns[db_path] = connect(db_path)
        return self._conns[db_path]

    # ─── Consulta (cualquier worker) ───

    def get(self, conn: sqlite3.Connection, job_id: str) -> Job | None:
        """El job, corra en este proceso o en otro. Uno interrumpido (sin latido) queda en error."""
        row = conn.execute("SELECT j.* FROM jobs j JOIN repos r ON r.id = j.repo_id WHERE j.id = ?", (job_id,)).fetchone()
        if row is None:
            self._jobs.pop(job_id, None)
            return None
        if job_id in self._jobs:
            job = self._jobs[job_id]
            job.team_id = row["team_id"]
            return job
        if _stale(row):
            in_transaction = conn.in_transaction
            conn.execute("UPDATE jobs SET status = 'error', error = ? WHERE id = ? AND status = 'running'", (json.dumps(INTERRUPTED), job_id))
            if not in_transaction:
                conn.commit()
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return _from_row(row, "") if row is not None else None

    def running_for_repo(self, conn: sqlite3.Connection, repo_id: str) -> Job | None:
        local = next((j for j in self._jobs.values() if j.repo_id == repo_id and j.status == "running"), None)
        if local:
            return local
        rows = conn.execute("SELECT * FROM jobs WHERE repo_id = ? AND status = 'running'", (repo_id,)).fetchall()
        alive = [r for r in rows if not _stale(r)]
        return _from_row(alive[0], "") if alive else None

    def forget_repo(self, repo_id: str) -> None:
        """Olvida los jobs terminados de un repo que se eliminó (los que siguen corriendo no se tocan)."""
        for job_id in [j.id for j in self._jobs.values() if j.repo_id == repo_id and j.status != "running"]:
            del self._jobs[job_id]

    def is_local(self, job: Job) -> bool:
        return job.id in self._jobs

    # ─── Eventos ───

    def _persist(self, job: Job) -> None:
        # Una cancelación hecha desde otro worker no se pisa
        self._conn(job.db_path).execute(
            """UPDATE jobs SET step = ?, total = ?, status = CASE WHEN status = 'cancelled' THEN status ELSE ? END, logs = ?, error = ?,
               commit_sha = ?, report_id = ?, done = ?, heartbeat = ? WHERE id = ?""",
            (job.step, job.total, job.status, json.dumps(job.logs, ensure_ascii=False), json.dumps(job.error, ensure_ascii=False) if job.error else None,
             job.commit, job.report_id, json.dumps(job.done) if job.done else None, time.time(), job.id),
        )
        self._conn(job.db_path).commit()

    def _emit(self, job: Job, msg: dict) -> None:
        if msg["type"] == "log":
            job.logs.append(msg["line"])
        self._persist(job)
        for q in job.listeners:
            q.put_nowait(msg)

    def subscribe(self, job: Job) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        q.put_nowait({"type": "snapshot", "job": job.public()})
        job.listeners.add(q)
        return q

    def unsubscribe(self, job: Job, q: asyncio.Queue) -> None:
        job.listeners.discard(q)

    async def follow_remote(self, settings: Settings, job_id: str) -> AsyncIterator[dict]:
        """Eventos de un job que corre en otro worker, reconstruidos leyendo su fila cada REMOTE_POLL_S."""
        conn = connect(settings.database_path)
        try:
            job = self.get(conn, job_id)
            if job is None:
                return
            yield {"type": "snapshot", "job": job.public()}
            while job.status == "running":
                await asyncio.sleep(REMOTE_POLL_S)
                new = self.get(conn, job_id)
                if new is None:
                    return
                for line in new.logs[len(job.logs):]:
                    yield {"type": "log", "line": line}
                for i in range(job.step, new.step):
                    yield {"type": "step_done", "index": i}
                    if i + 1 < new.total and (new.status == "running" or i + 1 < new.step):
                        name, command = fake.JOB_STEPS[i + 1]
                        yield {"type": "step", "index": i + 1, "total": new.total, "name": name, "command": command.format(branch=new.branch, url=new.url)}
                if new.status == "done" and new.done:
                    yield {"type": "done", "repo_id": new.repo_id, "report_id": new.report_id, **new.done}
                elif new.status == "error" and new.error:
                    yield {"type": "error", "step": new.step, **new.error}
                job = new
        finally:
            conn.close()

    # ─── Ciclo de vida ───

    def start(
        self, conn: sqlite3.Connection, settings: Settings, user_id: str, team_id: str, repo_id: str, url: str, name: str, branch: str, prev_cat: dict | None,
        sandbox: bool = True, analyzers: list[str] | None = None, index: bool = True,
    ) -> Job:
        seed = random.randrange(2**31)
        job = Job(
            id=f"job-{secrets.token_hex(8)}", user_id=user_id, team_id=team_id, repo_id=repo_id, url=url, name=name, branch=branch,
            seed=seed, cat=fake.next_categories(prev_cat, random.Random(seed)), db_path=settings.database_path,
            sandbox=sandbox, analyzers=list(analyzers or pipeline.ALL_ANALYZERS), index=index, logs=[f"$ ia-voy analyze {url} --branch {branch}"],
        )
        conn.execute(
            """INSERT INTO jobs (id, user_id, team_id, repo_id, url, name, branch, seed, cat, options, step, total, status, logs, heartbeat, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 'running', ?, ?, ?)""",
            (job.id, user_id, team_id, repo_id, url, name, branch, seed, json.dumps(job.cat), json.dumps(job.options), job.total,
             json.dumps(job.logs, ensure_ascii=False), time.time(), now_iso()),
        )
        conn.commit()
        self._jobs[job.id] = job
        self._launch(settings, job)
        return job

    def retry(self, conn: sqlite3.Connection, settings: Settings, job: Job) -> Job:
        """Reintenta en este proceso. Un job de otro worker (interrumpido) empieza de nuevo desde el clonado."""
        if not self.is_local(job):
            job.db_path = settings.database_path
            job.step = 0
            self._jobs[job.id] = job
        conn.execute("UPDATE jobs SET status = 'running', heartbeat = ? WHERE id = ?", (time.time(), job.id))
        conn.execute("UPDATE repos SET status = 'analizando', error = NULL WHERE id = ?", (job.repo_id,))
        conn.commit()
        job.status = "running"
        self._emit(job, {"type": "log", "line": "— Reintentando —"})
        job.started = time.monotonic()
        self._launch(settings, job)
        return job

    def cancel(self, settings: Settings, job: Job) -> None:
        if job.task and not job.task.done():
            job.task.cancel()
        job.status = "cancelled"
        with session(settings.database_path) as conn:
            # Si corre en otro worker, ese proceso lo ve en su siguiente latido y lo detiene
            conn.execute("UPDATE jobs SET status = 'cancelled' WHERE id = ?", (job.id,))
            has_reports = conn.execute("SELECT 1 FROM reports WHERE repo_id = ?", (job.repo_id,)).fetchone()
        _set_repo(settings, job.repo_id, "listo" if has_reports else "error", None if has_reports else "Análisis cancelado")

    def _launch(self, settings: Settings, job: Job) -> None:
        job.status = "running"
        job.error = None
        self._persist(job)
        job.task = asyncio.create_task(self._run(settings, job))
        if job.heartbeat is None or job.heartbeat.done():
            job.heartbeat = asyncio.create_task(self._beat(job))

    async def _beat(self, job: Job) -> None:
        """Latido del job mientras corre; detiene el job si lo cancelaron desde otro worker."""
        conn = self._conn(job.db_path)
        while job.status == "running":
            await asyncio.sleep(HEARTBEAT_S)
            row = conn.execute("SELECT status FROM jobs WHERE id = ?", (job.id,)).fetchone()
            if (row is None or row["status"] == "cancelled") and job.status == "running":
                job.status = "cancelled"
                if job.task and not job.task.done():
                    job.task.cancel()
                return
            conn.execute("UPDATE jobs SET heartbeat = ? WHERE id = ? AND status = 'running'", (time.time(), job.id))
            conn.commit()

    def _start_step(self, job: Job) -> None:
        name, command = fake.JOB_STEPS[job.step]
        command = command.format(branch=job.branch, url=job.url)
        self._emit(job, {"type": "step", "index": job.step, "total": job.total, "name": name, "command": command})
        self._emit(job, {"type": "log", "line": f"[{job.step + 1:02d}/{job.total}] {name} → {command}"})

    def _finish_step(self, job: Job, summary: str | None) -> None:
        if summary:
            self._emit(job, {"type": "log", "line": summary})
        self._emit(job, {"type": "log", "line": "  ✓ ok"})
        job.step += 1
        self._emit(job, {"type": "step_done", "index": job.step - 1})

    def _fail(self, settings: Settings, job: Job, err: CloneError) -> None:
        job.status = "error"
        job.error = {"title": err.title, "detail": err.detail, "hint": err.hint}
        self._emit(job, {"type": "log", "line": f"  ERROR: {err.detail}"})
        self._emit(job, {"type": "error", "step": job.step, **job.error})
        _set_repo(settings, job.repo_id, "error", err.title)

    async def _clone(self, settings: Settings, job: Job) -> bool:
        """Paso 1 real. Devuelve False si falló (el job queda en error)."""
        attempt = secrets.token_hex(4)
        token = _github_token(settings, job.user_id)
        clone = asyncio.create_task(asyncio.to_thread(self.cloner.clone, settings, job.repo_id, job.url, job.branch, token, attempt))
        try:
            result = await asyncio.shield(clone)
        except asyncio.CancelledError:
            def remove_attempt(finished: asyncio.Task) -> None:
                if not finished.cancelled():
                    finished.exception()
                path = clone_dir(settings, f"{job.repo_id}.tmp-{attempt}")
                try:
                    remove_tree(path)
                except OSError:
                    log.warning("No se pudo limpiar el clonado temporal de %s", job.repo_id, exc_info=True)

            clone.add_done_callback(remove_attempt)
            raise
        except CloneError as err:
            self._fail(settings, job, err)
            return False
        def promote() -> None:
            try:
                self.cloner.promote(settings, job.repo_id, attempt)
            finally:
                # El hilo puede terminar después de cancelar y eliminar el repo.
                with session(settings.database_path) as conn:
                    exists = conn.execute("SELECT 1 FROM repos WHERE id = ?", (job.repo_id,)).fetchone()
                if exists is None:
                    try:
                        remove_tree(clone_dir(settings, job.repo_id))
                    except OSError:
                        log.warning("No se pudo limpiar el clon de %s", job.repo_id, exc_info=True)
        await asyncio.to_thread(promote)
        job.commit = result.commit
        # Lo guardado en la app (editor, «Corregir con IA») que no está en GitHub se vuelve a aplicar sobre el clon nuevo
        for line in await asyncio.to_thread(self._reapply_changes, settings, job):
            self._emit(job, {"type": "log", "line": line})
        # IA voy analiza solo Python: sin Python no hay nada que analizar; con poco, se avisa.
        # El conteo ignora dependencias y entornos subidos al repo (node_modules, venv…).
        job.repo_languages = await asyncio.to_thread(languages.detect, clone_dir(settings, job.repo_id))
        py = languages.python_files(job.repo_languages)
        with session(settings.database_path) as conn:
            conn.execute("UPDATE repos SET files = ? WHERE id = ?", (py, job.repo_id))
        found = f"  lenguajes: {languages.summary(job.repo_languages)}"
        if py == 0:
            self._emit(job, {"type": "log", "line": found})
            self._fail(settings, job, CloneError(
                "El repositorio no tiene código Python",
                f"IA voy analiza proyectos Python y en este repositorio hay: {languages.summary(job.repo_languages)}.",
                "Elige un repositorio con archivos .py (los notebooks .ipynb todavía no se analizan).",
            ))
            return False
        code = sum(lang.files for lang in job.repo_languages if lang.name not in languages.MARKUP)
        if py * 2 < code:
            found += f"\n  aviso: solo {py} de {code} archivos de código son Python; el resto no se analiza"
        self._finish_step(job, f"  commit {result.commit} · {py} archivos .py · {result.seconds} s\n{found}")
        return True

    @staticmethod
    def _reapply_changes(settings: Settings, job: Job) -> list[str]:
        """Nunca detiene el análisis: si algo falla, se analiza el código de GitHub tal cual y se avisa."""
        from app.editor import cambios

        ws = Workspace(settings, job.repo_id)
        if not ws.exists():
            return []
        try:
            with session(settings.database_path) as conn:
                done = cambios.reapply(conn, ws, job.branch)
        except Exception:
            log.exception("No se pudieron volver a aplicar los cambios de la app en %s", job.repo_id)
            return ["  aviso: no se pudieron aplicar los cambios guardados en la app; se analiza el código de GitHub"]
        job.app_changes = done.applied
        return done.lines()

    @staticmethod
    def _app_tests(settings: Settings, repo_id: str) -> dict[str, str] | None:
        with session(settings.database_path) as conn:
            return pipeline.app_rule_tests(conn, settings, repo_id)[0]

    async def _analyze(self, settings: Settings, job: Job) -> bool:
        """
        Pasos 2-7. Ruff, Bandit y Radon corren en un hilo mientras el sandbox crea el entorno, instala las
        dependencias y corre pip-audit, pytest y coverage; la terminal avanza al terminar cada fase. Sin
        sandbox esos pasos se simulan. Deja `job.result` listo; devuelve False si el job quedó en error.
        """
        chosen = set(job.analyzers)
        needs_sandbox = bool(chosen & pipeline.SANDBOX_ANALYZERS)
        # Pruebas de reglas generadas y aprobadas en la app: van al sandbox sobre la copia del repo (tests/_ia_voy_reglas)
        overlay = await asyncio.to_thread(self._app_tests, settings, job.repo_id) if job.sandbox and needs_sandbox else None
        extra = ("analisis", overlay) if overlay else ()
        runner, reason = await asyncio.to_thread(sandbox.start, settings, job.repo_id, *extra) if job.sandbox and needs_sandbox else (None, None)
        if reason:
            self._emit(job, {"type": "log", "line": f"  aviso: sandbox {settings.sandbox} no disponible ({reason}); pytest, coverage y pip-audit se simulan"})
        static_task = asyncio.create_task(asyncio.to_thread(pipeline.analyze_static, settings, job.repo_id, job.analyzers))
        static: pipeline.StaticResult | None = None
        try:
            while job.step <= pipeline.COVERAGE_STEP:
                self._start_step(job)
                phase = pipeline.SANDBOX_PHASE.get(job.step) if runner else None
                if runner and phase:
                    done = await runner.wait(phase)
                    summary = pipeline.phase_summary(job.step, done, runner.output()) if pipeline.chosen(job.step, chosen) else pipeline.OMITTED
                    if job.step == pipeline.VENV_STEP and not done.ok:
                        # Falló el sandbox mismo (no el repo): se sigue con las pruebas simuladas
                        runner.close()
                        runner = None
                        summary += "\n  aviso: pytest, coverage y pip-audit se simulan"
                else:
                    if job.step >= pipeline.BANDIT_STEP and static is None:
                        static = await static_task
                        if runner is None:
                            job.result = await asyncio.to_thread(pipeline.build, settings, job.repo_id, static, None, job.branch, job.commit, job.seed, job.cat, job.analyzers)
                    await asyncio.sleep(settings.job_step_seconds)
                    if job.step in (pipeline.VENV_STEP, pipeline.INSTALL_STEP) and not needs_sandbox:
                        summary = "  omitido: no hace falta (no se eligió pip-audit, pytest ni coverage)"
                    elif not pipeline.chosen(job.step, chosen):
                        summary = pipeline.OMITTED
                    else:
                        summary = pipeline.step_summary(job.step, job.result) if job.result else pipeline.bandit_summary(static.findings) if static else None
                self._finish_step(job, summary)
            if job.result is None:
                static = static or await static_task
                out = runner.output() if runner else None
                job.result = await asyncio.to_thread(pipeline.build, settings, job.repo_id, static, out, job.branch, job.commit, job.seed, job.cat, job.analyzers)
        except AnalyzerError as exc:
            self._fail(settings, job, CloneError("Los analizadores fallaron", str(exc), "Vuelve a intentarlo; si se repite, revisa el log del backend."))
            return False
        finally:
            if runner:
                runner.close()
        return True

    async def _auto_rules(self, settings: Settings, job: Job) -> asyncio.Task | None:
        """Si el repo no trae reglas y el proyecto no tiene, empieza a sacarlas de su documento de requisitos (app.projects.reglas_auto)."""
        from app.projects import reglas_auto

        try:
            document = await asyncio.to_thread(reglas_auto.pending_document, settings, job.repo_id)
        except Exception:
            log.exception("No se pudo revisar si %s necesita reglas", job.repo_id)
            return None
        if not document:
            return None
        if document == reglas_auto.PROPOSAL:
            self._emit(job, {"type": "log", "line": "  reglas: el repo no trae reglas ni documento de requisitos; te propongo unas mientras se analiza"})
            return asyncio.create_task(asyncio.to_thread(reglas_auto.run_proposal, settings, job.repo_id, job.name, job.user_id), name=document)
        how = "" if reglas_auto.importar.is_proposed(document) else " con IA"
        self._emit(job, {"type": "log", "line": f"  reglas: el repo no trae reglas; las saco de {document}{how} mientras se analiza"})
        # El nombre de la tarea es el documento: el paso 10 lo menciona
        return asyncio.create_task(asyncio.to_thread(reglas_auto.run, settings, job.repo_id, job.name, job.user_id, document), name=document)

    async def _run(self, settings: Settings, job: Job) -> None:
        try:
            # Un reintento retoma el paso donde falló; si fue el clonado, se vuelve a clonar
            if job.step == 0:
                self._start_step(job)
                if not await self._clone(settings, job):
                    return
            # Reglas de negocio desde el documento de requisitos del repo, mientras corren los analizadores
            rules_task = await self._auto_rules(settings, job)
            if job.result is None and not await self._analyze(settings, job):
                if rules_task:
                    rules_task.cancel()
                return
            while job.step < job.total:
                self._start_step(job)
                if job.step == INDEX_STEP:
                    # Paso 12, real: índice del asistente (no detiene el análisis si falla)
                    summary = await asyncio.to_thread(index_for_job, settings, job.repo_id) if job.index else pipeline.OMITTED
                elif not pipeline.chosen(job.step, set(job.analyzers)):
                    await asyncio.sleep(settings.job_step_seconds)
                    summary = pipeline.OMITTED
                else:
                    await asyncio.sleep(settings.job_step_seconds)
                    summary = pipeline.step_summary(job.step, job.result)
                    if job.step == pipeline.RULES_STEP and rules_task:
                        # El proyecto no tenía reglas al empezar: las únicas son las que se están sacando del documento (borradores,
                        # aunque la lectura termine antes de este paso). Sin esto decía «sin reglas declaradas»
                        summary = (
                            "  reglas propuestas por el programa: se comprueban cuando confirmes que aplican a tu sistema "
                            "(Configuración → Reglas)"
                            if rules_task.get_name() == PROPOSAL_TASK else
                            f"  reglas sacadas de {rules_task.get_name()}: entran en borrador y se comprueban desde el próximo análisis, "
                            "cuando las apruebes («Preparar todo» en Configuración → Reglas)"
                        )
                self._finish_step(job, summary)
            if rules_task:
                if not rules_task.done():
                    waiting = "proponer las reglas" if rules_task.get_name() == PROPOSAL_TASK else "leer el documento de requisitos"
                    self._emit(job, {"type": "log", "line": f"  reglas: terminando de {waiting}…"})
                self._emit(job, {"type": "log", "line": (await rules_task).line})
            num, score = _save_report(settings, job)
            job.status = "done"
            job.done = {"num": num, "score": score}
            self._emit(job, {"type": "log", "line": f"Análisis #{num} completado."})
            self._emit(job, {"type": "done", "repo_id": job.repo_id, "report_id": job.report_id, "num": num, "score": score})
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            # Nunca dejar un job colgado en "running": el usuario ve el error y puede reintentar
            log.exception("Fallo inesperado en el job %s", job.id)
            self._fail(settings, job, CloneError("Error inesperado durante el análisis", f"{type(exc).__name__}: {exc}", "Vuelve a intentarlo; si se repite, revisa la terminal del backend."))


def _github_token(settings: Settings, user_id: str) -> str | None:
    with session(settings.database_path) as conn:
        account = GithubAccountStore(conn, Fernet(settings.token_encryption_key)).get(user_id)
    return account.token if account else None


def _set_repo(settings: Settings, repo_id: str, status: str, error: str | None) -> None:
    with session(settings.database_path) as conn:
        conn.execute("UPDATE repos SET status = ?, error = ? WHERE id = ?", (status, error, repo_id))


def _save_report(settings: Settings, job: Job) -> tuple[int, float]:
    """Guarda el reporte con sus hallazgos (app.analyses) y las reglas de negocio, y devuelve (número, score global)."""
    with session(settings.database_path) as conn:
        store = AnalysisStore(conn)
        job.result.report.duration_s = round(time.monotonic() - job.started)
        job.result.report.languages = [{"name": lang.name, "files": lang.files} for lang in job.repo_languages]
        job.report_id, num = store.save_report(job.repo_id, job.result.report, Workspace(settings, job.repo_id))
        conn.execute("UPDATE reports SET app_changes = ? WHERE id = ?", (json.dumps(job.app_changes), job.report_id))
        if job.result.rules is not None:
            RulesStore(conn).save(job.report_id, job.result.rules)
        conn.execute("UPDATE repos SET status = 'listo', error = NULL, branch = ? WHERE id = ?", (job.branch, job.repo_id))
        score = report_scores(store, store.report(job.report_id), store.config(job.repo_id)).global_
    return num, score


jobs = JobManager()
