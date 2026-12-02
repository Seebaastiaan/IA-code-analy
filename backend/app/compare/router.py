"""
Comparativa entre dos análisis del mismo repo (docs/FRONTEND_SPEC.md §5.10 y §6.7):
GET /api/repos/{id}/analyses (opciones de los selectores A/B) y POST /api/diff.

Cada análisis guarda sus hallazgos con ids nuevos, así que un mismo problema no conserva su id entre
reportes. Se reconoce por su huella: herramienta, regla, archivo y texto de la línea señalada (no el
número de línea, que cambia en cuanto se edita algo arriba).
"""

import json
import sqlite3
from collections import Counter
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.analyses.access import Analyses, UserId, require_repo
from app.analyses.reglas_store import RulesStore
from app.analyses.schemas import Finding, Scores
from app.analyses.store import AnalysisStore
from app.analyses.views import finding_view, scores, visible
from app.errors import ApiError

router = APIRouter(prefix="/api", tags=["comparativa"])

MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
MAX_OPTIONS = 100


class AnalysisOption(BaseModel):
    id: str
    label: str


class DiffRequest(BaseModel):
    base: str = Field(min_length=1, max_length=100)
    target: str = Field(min_length=1, max_length=100)


# Estados en los que el código no sigue la regla
BROKEN = ("no_cumple", "no_implementada")


class RuleChange(BaseModel):
    id: str
    title: str
    severity: str
    # Estado en A y en B; None = la regla no estaba en ese análisis
    before: str | None
    after: str | None
    # mejoro: ahora se cumple · empeoro: dejó de cumplirse · nueva / quitada · otro: cualquier otro cambio de estado
    kind: str


class RulesDiff(BaseModel):
    # False = ese análisis no revisó reglas (anterior a ellas o sin reglas aprobadas)
    a_checked: bool
    b_checked: bool
    # Cuántas se cumplen y cuántas había en cada lado
    a_cumplen: int
    b_cumplen: int
    a_total: int
    b_total: int
    # Solo las que cambiaron, primero las que empeoraron
    changes: list[RuleChange]


class DiffResponse(BaseModel):
    a: Scores
    b: Scores
    new: list[Finding]
    resolved: list[Finding]
    # None = ninguno de los dos análisis revisó reglas de negocio
    rules: RulesDiff | None = None
    # Archivos guardados en la app (aún no en GitHub) que midió cada análisis (app.editor.cambios)
    a_app_changes: list[str] = []
    b_app_changes: list[str] = []


def _fecha(iso: str) -> str:
    try:
        d = datetime.fromisoformat(iso)
    except ValueError:
        return iso[:10]
    return f"{d.day:02d} {MESES[d.month - 1]}"


def label(report: sqlite3.Row) -> str:
    """Ej. "#4 · 17 oct · main". La rama va en la etiqueta: así también se comparan ramas entre sí."""
    return f"#{report['num']} · {_fecha(report['created_at'])} · {report['branch']}"


def fingerprint(row: sqlite3.Row) -> tuple[str, str, str, str]:
    return (row["tool"], row["rule"], row["file"], (row["code"] or "").strip())


def unmatched(rows: list[sqlite3.Row], other: list[sqlite3.Row]) -> list[sqlite3.Row]:
    """Hallazgos de `rows` sin pareja en `other`. Cuenta repetidos: 3 iguales contra 1 deja 2 sin pareja."""
    pool = Counter(fingerprint(r) for r in other)
    out = []
    for r in rows:
        key = fingerprint(r)
        if pool[key]:
            pool[key] -= 1
        else:
            out.append(r)
    return out


KIND_ORDER = {"empeoro": 0, "mejoro": 1, "otro": 2, "nueva": 3, "quitada": 4}


def _kind(before: str | None, after: str | None) -> str:
    if before is None:
        return "nueva"
    if after is None:
        return "quitada"
    if before == "cumple" and after in BROKEN:
        return "empeoro"
    if before != "cumple" and after == "cumple":
        return "mejoro"
    return "otro"


def rules_diff(conn: sqlite3.Connection, a: sqlite3.Row, b: sqlite3.Row) -> RulesDiff | None:
    """Regla por regla, qué cambió de A a B (se reconocen por su id: RN-001…)."""
    store = RulesStore(conn)
    checked_a, checked_b = store.check(a["id"]) is not None, store.check(b["id"]) is not None
    if not checked_a and not checked_b:
        return None
    rows_a = {r["rule_id"]: r for r in store.results(a["id"])}
    rows_b = {r["rule_id"]: r for r in store.results(b["id"])}
    changes = []
    for rule_id in dict.fromkeys([*rows_b, *rows_a]):
        ra, rb = rows_a.get(rule_id), rows_b.get(rule_id)
        before, after = ra["status"] if ra else None, rb["status"] if rb else None
        if before == after:
            continue
        row = rb or ra
        changes.append(RuleChange(id=rule_id, title=row["title"], severity=row["severity"], before=before, after=after, kind=_kind(before, after)))
    changes.sort(key=lambda c: KIND_ORDER[c.kind])
    def cumplen(rows: dict[str, sqlite3.Row]) -> int:
        return sum(r["status"] == "cumple" for r in rows.values())

    return RulesDiff(
        a_checked=checked_a, b_checked=checked_b, a_cumplen=cumplen(rows_a), b_cumplen=cumplen(rows_b),
        a_total=len(rows_a), b_total=len(rows_b), changes=changes,
    )


def _own_report(store: AnalysisStore, user_id: str, report_id: str) -> sqlite3.Row:
    """El reporte si su repo es del usuario; 404 en cualquier otro caso para no revelar que existe."""
    report = store.report(report_id.strip())
    if report is None:
        raise ApiError(404, "not_found", "Análisis no encontrado")
    try:
        require_repo(store, user_id, report["repo_id"])
    except ApiError as exc:
        raise ApiError(404, "not_found", "Análisis no encontrado") from exc
    return report


@router.get("/repos/{repo_id}/analyses", response_model=list[AnalysisOption])
def analyses(repo_id: str, store: Analyses, user_id: UserId) -> list[AnalysisOption]:
    """Análisis del repo, del más reciente al más antiguo (el frontend compara por defecto [1] contra [0])."""
    require_repo(store, user_id, repo_id)
    rows = store.recent_reports(repo_id, MAX_OPTIONS)[::-1]
    return [AnalysisOption(id=r["id"], label=label(r)) for r in rows]


@router.post("/diff", response_model=DiffResponse)
def diff(body: DiffRequest, store: Analyses, user_id: UserId) -> DiffResponse:
    a = _own_report(store, user_id, body.base)
    b = _own_report(store, user_id, body.target)
    if a["repo_id"] != b["repo_id"]:
        raise ApiError(422, "different_repos", "Solo se pueden comparar análisis del mismo repositorio")

    # La configuración actual (reglas ignoradas, rutas excluidas, pesos) se aplica a los dos lados por igual
    cfg = store.config(a["repo_id"])
    rows_a, rows_b = visible(store.findings(a["id"]), cfg), visible(store.findings(b["id"]), cfg)
    open_a = [f for f in rows_a if f["status"] == "open"]
    open_b = [f for f in rows_b if f["status"] == "open"]

    return DiffResponse(
        a=scores(a, rows_a, cfg),
        b=scores(b, rows_b, cfg),
        # "Nuevos" llevan ids de B: el frontend abre el reporte B con ese hallazgo
        new=[finding_view(f, with_code=False) for f in unmatched(open_b, open_a)],
        resolved=[finding_view(f, with_code=False).model_copy(update={"status": "resolved"}) for f in unmatched(open_a, open_b)],
        rules=rules_diff(store.conn, a, b),
        a_app_changes=json.loads(a["app_changes"] or "[]"),
        b_app_changes=json.loads(b["app_changes"] or "[]"),
    )
