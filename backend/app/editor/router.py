"""Editor de código y correcciones automáticas (docs/FRONTEND_SPEC.md §5.8 y §6.5)."""

import difflib
import json
import sqlite3
from collections import defaultdict
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.analyses.access import Analyses, UserId, require_repo
from app.analyses.analyzers import (
    AnalyzerError,
    diff_patches,
    fix_content,
    static_findings,
)
from app.analyses.models import FindingInput
from app.analyses.store import AnalysisStore
from app.analyses.views import SEV_ORDER, fix_kind, report_analyzers, report_scores, visible
from app.analyses.workspace import Workspace, language_of, snippet
from app.assistant.llm import LLM, LlmError
from app.config import Settings, get_settings
from app.editor import cambios
from app.editor.ai_fix import Target, ai_fix, bump_requirement, fix_version, locate
from app.errors import ApiError

router = APIRouter(prefix="/api", tags=["editor"])

# Herramientas cuyo resultado se puede recalcular al guardar un archivo
REANALYZED_TOOLS = {"Ruff", "Bandit"}
MAX_FIX_FINDINGS = 50
# Archivos que se corrigen con IA en una sola petición (una llamada al modelo por archivo)
MAX_AI_FILES = 5

Config = Annotated[Settings, Depends(get_settings)]


class TreeEntry(BaseModel):
    path: str
    dir: str
    open_findings: int
    worst: Literal["alta", "media", "baja"] | None


class FileResponse(BaseModel):
    path: str
    language: str
    content: str


class SaveFileRequest(BaseModel):
    repo_id: str = Field(max_length=64)
    path: str = Field(max_length=500)
    content: str
    # Reglas que «Corregir con IA» arregló en este archivo: quedan corregidas hasta el siguiente análisis
    rule_ids: list[str] = Field(default_factory=list, max_length=50)


class SaveFileResponse(BaseModel):
    resolved_ids: list[int]
    # Hallazgos que aparecieron con el cambio (ya forman parte del último reporte)
    new_ids: list[int]
    score_before: float
    score_after: float


class AppChange(BaseModel):
    path: str
    branch: str
    # pendiente (se aplica en el siguiente análisis) | aplicado | conflicto (cambió en GitHub) | otra_rama
    status: str
    updated_at: str
    # Líneas agregadas y quitadas respecto al archivo original
    added: int
    removed: int


class RuleFix(BaseModel):
    rule_id: str
    files: list[str]
    created_at: str


class AppChangesView(BaseModel):
    changes: list[AppChange]
    # Reglas corregidas con IA después del último análisis: se comprueban en el siguiente
    rule_fixes: list[RuleFix]


class FixRequest(BaseModel):
    repo_id: str = Field(max_length=64)
    finding_ids: list[int] = Field(min_length=1, max_length=MAX_FIX_FINDINGS)


class Patch(BaseModel):
    file: str
    line: int
    original: str
    text: str | None


class FixResponse(BaseModel):
    patches: list[Patch]
    # Qué cambió la IA y por qué, por archivo (vacío si solo hubo correcciones de Ruff o de versión)
    notes: list[str] = Field(default_factory=list)


def get_fix_llm(settings: Config) -> LLM | None:
    """El LLM para las correcciones con IA; None si no hay clave de IA (las de Ruff funcionan igual)."""
    return LLM(settings) if settings.llm_enabled else None


FixLlm = Annotated[LLM | None, Depends(get_fix_llm)]


def _llm_failure(exc: LlmError) -> ApiError:
    if exc.rate_limited:
        return ApiError(503, "llm_rate_limited", "La IA está saturada en este momento; vuelve a intentar la corrección en un minuto")
    return ApiError(503, "llm_unavailable", f"No se pudo generar la corrección con IA: {exc}")


def workspace(settings: Settings, repo_id: str) -> Workspace:
    ws = Workspace(settings, repo_id)
    if not ws.exists():
        raise ApiError(404, "not_cloned", "Este repositorio aún no se ha clonado. Vuelve a analizarlo.")
    return ws


def analyzer_failure(exc: AnalyzerError) -> ApiError:
    return ApiError(502, "analyzer_failed", f"No se pudo analizar el archivo: {exc}")


@router.get("/repos/{repo_id}/tree", response_model=list[TreeEntry])
def tree(repo_id: str, store: Analyses, user_id: UserId, settings: Config) -> list[TreeEntry]:
    require_repo(store, user_id, repo_id)
    cfg = store.config(repo_id)
    latest = store.latest_report(repo_id)
    by_file: dict[str, list[str]] = defaultdict(list)
    if latest:
        for f in visible(store.findings(latest["id"]), cfg):
            if f["status"] == "open":
                by_file[f["file"]].append(f["sev"])
    entries = []
    for path in workspace(settings, repo_id).list_files(cfg.excluded):
        sevs = by_file.get(path, [])
        entries.append(TreeEntry(path=path, dir=path.rsplit("/", 1)[0] if "/" in path else "", open_findings=len(sevs), worst=min(sevs, key=SEV_ORDER.get) if sevs else None))
    # Agrupado por carpeta (el árbol del frontend pinta un encabezado al cambiar de carpeta)
    return sorted(entries, key=lambda e: (e.dir, e.path))


@router.get("/file", response_model=FileResponse)
def read_file(store: Analyses, user_id: UserId, settings: Config, repo: str = Query(max_length=64), path: str = Query(max_length=500)) -> FileResponse:
    require_repo(store, user_id, repo)
    return FileResponse(path=path, language=language_of(path), content=workspace(settings, repo).read(path))


def _match(existing: sqlite3.Row, current: list[FindingInput], lines: list[str]) -> FindingInput | None:
    """El resultado actual que corresponde a un hallazgo previo: misma regla y mismo texto de línea (el más cercano)."""
    candidates = [
        f for f in current
        if f.rule == existing["rule"] and (not existing["code"] or (f.line <= len(lines) and lines[f.line - 1].rstrip("\r") == existing["code"]))
    ]
    return min(candidates, key=lambda f: abs(f.line - existing["line"]), default=None)


def analyze_file(ws: Workspace, path: str, content: str, report: sqlite3.Row) -> list[FindingInput]:
    """Ruff y Bandit del archivo, solo los que se usaron en el reporte (no se cuelan hallazgos de uno apagado)."""
    try:
        found = static_findings(content, path, ws.root)
    except AnalyzerError as exc:
        raise analyzer_failure(exc) from exc
    # Reportes viejos no guardan la lista: corrieron todos
    used = {a.lower() for a in report_analyzers(report)} or {t.lower() for t in REANALYZED_TOOLS}
    return [f for f in found if f.tool.lower() in used]


def reanalyze_file(store: AnalysisStore, report_id: str, path: str, content: str, current: list[FindingInput]) -> tuple[list[int], list[int]]:
    """Con los resultados `current` de Ruff y Bandit del archivo: resuelve lo que ya no aparece y agrega lo nuevo."""
    lines = content.split("\n")
    resolved = []
    for f in store.findings(report_id, file=path):
        if f["status"] != "open" or f["tool"] not in REANALYZED_TOOLS:
            continue
        match = _match(f, current, lines)
        if match is None:
            resolved.append(f["id"])
            continue
        current.remove(match)
        if match.line != f["line"]:
            store.move_finding(f["id"], match.line, snippet(lines, match.line))
    store.resolve_findings(resolved)
    new_ids = store.add_findings(report_id, current, lines_by_file={path: lines})
    return resolved, new_ids


@router.put("/file", response_model=SaveFileResponse)
def save_file(body: SaveFileRequest, store: Analyses, user_id: UserId, settings: Config) -> SaveFileResponse:
    """Guarda (con respaldo) y re-analiza el archivo; devuelve el efecto en el score del último reporte."""
    repo = require_repo(store, user_id, body.repo_id)
    return _save(store, settings, repo, body.path, body.content, body.rule_ids)


def _save(store: AnalysisStore, settings: Settings, repo: sqlite3.Row, path: str, content: str, rule_ids: list[str]) -> SaveFileResponse:
    ws = workspace(settings, repo["id"])
    latest = store.latest_report(repo["id"])
    cfg = store.config(repo["id"])
    before = report_scores(store, latest, cfg).global_ if latest else 0.0
    reanalyze = latest is not None and path.endswith(".py")
    # Se analiza ANTES de escribir: si Ruff o Bandit fallan no se guarda nada, en vez de dejar el archivo
    # cambiado y el reporte con los hallazgos (y el código) de la versión anterior
    current = analyze_file(ws, path, content, latest) if reanalyze else []
    try:
        original = ws.read(path)
    except ApiError:
        original = None  # no es texto o pasa de 1 MB: se guarda igual, pero no se puede seguir como cambio
    ws.write(path, content)
    # Lo guardado no está en GitHub: se recuerda para volver a aplicarlo cuando el siguiente análisis clone de nuevo
    if original is not None:
        cambios.record(store.conn, repo["id"], repo["branch"], path, original, content, rule_ids)
    if not reanalyze:
        return SaveFileResponse(resolved_ids=[], new_ids=[], score_before=before, score_after=before)
    resolved, new_ids = reanalyze_file(store, latest["id"], path, content, current)
    after = report_scores(store, latest, cfg).global_
    return SaveFileResponse(resolved_ids=resolved, new_ids=new_ids, score_before=before, score_after=after)


def _counts(row: sqlite3.Row) -> tuple[int, int]:
    added = removed = 0
    for line in difflib.unified_diff(row["base"].splitlines(), row["content"].splitlines(), lineterm=""):
        if line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    return added, removed


def _changes_view(store: AnalysisStore, repo_id: str) -> AppChangesView:
    latest = store.latest_report(repo_id)
    rows = cambios.changes(store.conn, repo_id)
    return AppChangesView(
        changes=[
            AppChange(path=r["path"], branch=r["branch"], status=r["status"], updated_at=r["updated_at"], added=a, removed=d)
            for r in rows
            for a, d in [_counts(r)]
        ],
        rule_fixes=[
            RuleFix(rule_id=r["rule_id"], files=json.loads(r["files"]), created_at=r["created_at"])
            for r in cambios.pending_rule_fixes(store.conn, repo_id, latest["created_at"] if latest else None)
        ],
    )


@router.get("/repos/{repo_id}/changes", response_model=AppChangesView)
def list_changes(repo_id: str, store: Analyses, user_id: UserId) -> AppChangesView:
    """Lo guardado en la app que todavía no está en GitHub y las reglas corregidas que faltan por comprobar."""
    require_repo(store, user_id, repo_id)
    return _changes_view(store, repo_id)


@router.get("/repos/{repo_id}/changes/patch")
def download_patch(repo_id: str, store: Analyses, user_id: UserId) -> Response:
    """Los cambios como parche: `git apply cambios.patch` en el repo y se suben con un commit."""
    repo = require_repo(store, user_id, repo_id)
    text = cambios.patch(cambios.changes(store.conn, repo_id))
    if not text:
        raise ApiError(404, "no_changes", "No hay cambios guardados en la app")
    name = repo["name"].rsplit("/", 1)[-1]
    return Response(text, media_type="text/x-diff", headers={"Content-Disposition": f'attachment; filename="{name}-cambios.patch"'})


@router.delete("/repos/{repo_id}/changes", response_model=AppChangesView)
def discard_change(repo_id: str, store: Analyses, user_id: UserId, settings: Config, path: str = Query(max_length=500)) -> AppChangesView:
    """
    Descarta el cambio de `path`: si la copia de trabajo tiene la versión guardada, vuelve al original (y se re-analiza
    como al guardar); si no (conflicto u otra rama), solo deja de seguirse.
    """
    repo = require_repo(store, user_id, repo_id)
    row = store.conn.execute("SELECT * FROM app_changes WHERE repo_id = ? AND path = ?", (repo_id, path)).fetchone()
    if row is None:
        raise ApiError(404, "not_found", f"{path} no tiene cambios guardados en la app")
    ws = workspace(settings, repo_id)
    try:
        current = ws.read(path)
    except ApiError:
        current = None
    if current == row["content"] and row["status"] != cambios.OTRA_RAMA:
        # Guardar el original borra el cambio (cambios.record) y re-analiza el archivo
        _save(store, settings, repo, path, row["base"], [])
    cambios.forget(store.conn, repo_id, path)
    return _changes_view(store, repo_id)


@router.post("/fix", response_model=FixResponse)
def fix(body: FixRequest, store: Analyses, user_id: UserId, settings: Config, llm: FixLlm) -> FixResponse:
    """
    Parches de las correcciones, calculados sobre la versión guardada de cada archivo y en este orden: las de
    Ruff, el cambio de versión de pip-audit y, para el resto (Bandit, Ruff sin fix, pruebas que fallan…), la
    propuesta de la IA. Nada se guarda: el editor muestra el diff y la persona decide.
    """
    require_repo(store, user_id, body.repo_id)
    latest = store.latest_report(body.repo_id)
    rows = store.findings_by_id(body.finding_ids)
    if latest is None or len(rows) != len(set(body.finding_ids)) or any(r["report_id"] != latest["id"] for r in rows):
        raise ApiError(404, "not_found", "Hallazgo no encontrado en el último análisis")
    fixable = [r for r in rows if fix_kind(r) and r["status"] == "open"]
    if not fixable:
        raise ApiError(422, "fix_unavailable", "Estos hallazgos no tienen corrección")
    ws = workspace(settings, body.repo_id)
    # Primero se sincroniza el reporte con el archivo guardado: si ya se corrigió (p. ej. un guardado anterior
    # que no pudo re-analizar), el hallazgo queda resuelto en vez de pedirle a la IA corregir código que ya cambió
    stale: set[int] = set()
    for path in {r["file"] for r in fixable if r["file"].endswith(".py") and r["tool"] in REANALYZED_TOOLS}:
        content = ws.read(path)
        stale.update(reanalyze_file(store, latest["id"], path, content, analyze_file(ws, path, content, latest))[0])
    fixable = [r for r in fixable if r["id"] not in stale]
    if not fixable:
        raise ApiError(409, "already_fixed", "El archivo ya tiene esta corrección: el reporte mostraba la versión anterior y el hallazgo quedó resuelto")
    by_file: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for r in fixable:
        by_file[r["file"]].append(r)
    ai_files = [path for path, items in by_file.items() if any(fix_kind(r) == "ia" for r in items)]
    if ai_files and llm is None:
        raise ApiError(503, "llm_not_configured", "Las correcciones con IA necesitan OPENAI_API_KEY en backend/.env; las de Ruff funcionan sin ella")
    if len(ai_files) > MAX_AI_FILES:
        raise ApiError(422, "too_many_files", f"Corrige con IA hasta {MAX_AI_FILES} archivos a la vez")
    patches, notes = _fix_patches(ws, by_file, llm)
    return FixResponse(patches=[Patch(**p) for p in patches], notes=notes)


def _fix_patches(ws: Workspace, by_file: dict[str, list[sqlite3.Row]], llm: LLM | None) -> tuple[list[dict], list[str]]:
    patches, notes = [], []
    for path, items in by_file.items():
        content = ws.read(path)
        current = content
        ruff = [(r["rule"], r["code"], r["line"]) for r in items if fix_kind(r) == "auto" and r["tool"] == "Ruff"]
        if ruff:
            try:
                current = fix_content(current, path, ws.root, ruff)
            except AnalyzerError as exc:
                raise analyzer_failure(exc) from exc
            except ApiError:
                # La corrección de Ruff ya no aplica; si hay otras en el archivo, se siguen con esas
                if len(items) == len(ruff):
                    raise
        for r in items:
            if fix_kind(r) == "auto" and r["tool"] == "pip-audit" and (version := fix_version(r["rec"])):
                current = bump_requirement(current, locate(current.split("\n"), r), version)
        ai = [r for r in items if fix_kind(r) == "ia"]
        if ai:
            lines = current.split("\n")
            targets = [Target(r["id"], r["tool"], r["rule"], locate(lines, r), r["msg"], r["rec"]) for r in ai]
            try:
                current, note = ai_fix(llm, path, current, targets)
            except LlmError as exc:
                raise _llm_failure(exc) from exc
            except ApiError as exc:
                # Sin cambio de la IA pero con correcciones de Ruff o de versión en el archivo: se entregan esas
                if exc.status != 409 or current == content:
                    raise
                note = "la IA no propuso cambios para los demás hallazgos"
            if note:
                notes.append(f"{path}: {note}")
        patches += diff_patches(path, content, current)
    if not patches:
        raise ApiError(409, "fix_unavailable", "La corrección ya no aplica: el código cambió o el hallazgo se resolvió")
    return patches, notes