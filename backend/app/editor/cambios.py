"""
Cambios guardados en la app (editor, correcciones con IA) que todavía no están en GitHub.

Un análisis nuevo vuelve a clonar el repo y reemplaza la copia de trabajo: sin esto, lo guardado en el editor se
perdía y el análisis medía el código de antes. Por cada archivo se guarda su versión original (la del clon) y la
guardada. Después de clonar (app.analysis.jobs) se vuelve a aplicar cada cambio cuyo archivo sigue igual en GitHub:
- el archivo de GitHub es el original → se aplica el cambio («aplicado»);
- el archivo de GitHub ya es la versión guardada → el cambio ya se subió y se olvida;
- el archivo cambió en GitHub por otro lado → no se pisa («conflicto»): la persona decide;
- el análisis es de otra rama → se deja para cuando se analice la suya («otra_rama»).

También se recuerda qué reglas se corrigieron con «Corregir con IA» (`app_rule_fixes`): quedan «corregidas, falta
comprobarlas» hasta el siguiente análisis, que corre sus pruebas sobre el código con los cambios.
"""

import difflib
import json
import sqlite3
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.analyses.workspace import Workspace
from app.errors import ApiError

# Estados de un cambio (columna status)
PENDIENTE = "pendiente"
APLICADO = "aplicado"
CONFLICTO = "conflicto"
OTRA_RAMA = "otra_rama"


def now_iso() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


@dataclass
class Reapplied:
    """Lo que pasó con los cambios de la app al clonar de nuevo."""

    applied: list[str] = field(default_factory=list)
    # Ya estaban en GitHub: se olvidaron
    merged: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    other_branch: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        """Para la terminal del análisis."""
        out = []
        if self.applied:
            out.append(f"  cambios de la app: {len(self.applied)} archivo(s) guardado(s) en la app se aplican al código (aún no están en GitHub): {', '.join(self.applied)}")
        if self.merged:
            out.append(f"  cambios de la app: {', '.join(self.merged)} ya está(n) en GitHub; dejan de seguirse")
        if self.conflicts:
            out.append(f"  aviso: {', '.join(self.conflicts)} cambió en GitHub y también en la app; se analiza la versión de GitHub (decide en el reporte)")
        if self.other_branch:
            out.append(f"  cambios de la app: {', '.join(self.other_branch)} se guardó en otra rama; no se aplica en esta")
        return out


def changes(conn: sqlite3.Connection, repo_id: str) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM app_changes WHERE repo_id = ? ORDER BY path", (repo_id,)).fetchall()


def record(conn: sqlite3.Connection, repo_id: str, branch: str, path: str, before: str, after: str, rule_ids: list[str]) -> None:
    """
    Anota que `path` pasó de `before` a `after` en la copia de trabajo. La versión original es la del primer guardado; si
    el cambio quedó en conflicto o era de otra rama, la copia ya tiene otra versión de GitHub y esa pasa a ser la original.
    Volver al original borra el cambio.
    """
    row = conn.execute("SELECT base, status FROM app_changes WHERE repo_id = ? AND path = ?", (repo_id, path)).fetchone()
    base = row["base"] if row is not None and row["status"] in (PENDIENTE, APLICADO) else before
    if after == base:
        conn.execute("DELETE FROM app_changes WHERE repo_id = ? AND path = ?", (repo_id, path))
        _drop_rule_files(conn, repo_id, path)
    else:
        conn.execute(
            """INSERT INTO app_changes (repo_id, path, branch, base, content, status, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (repo_id, path) DO UPDATE SET branch = excluded.branch, base = excluded.base, content = excluded.content,
               status = excluded.status, updated_at = excluded.updated_at""",
            (repo_id, path, branch, base, after, PENDIENTE, now_iso()),
        )
        for rule_id in dict.fromkeys(rule_ids):
            old = conn.execute("SELECT files FROM app_rule_fixes WHERE repo_id = ? AND rule_id = ?", (repo_id, rule_id)).fetchone()
            files = sorted({*json.loads(old["files"]), path}) if old else [path]
            conn.execute(
                """INSERT INTO app_rule_fixes (repo_id, rule_id, files, created_at) VALUES (?, ?, ?, ?)
                   ON CONFLICT (repo_id, rule_id) DO UPDATE SET files = excluded.files, created_at = excluded.created_at""",
                (repo_id, rule_id, json.dumps(files), now_iso()),
            )
    conn.commit()


def _drop_rule_files(conn: sqlite3.Connection, repo_id: str, path: str) -> None:
    """Quita `path` de las reglas corregidas; la que se queda sin archivos deja de estar corregida."""
    for row in conn.execute("SELECT rule_id, files FROM app_rule_fixes WHERE repo_id = ?", (repo_id,)).fetchall():
        files = [f for f in json.loads(row["files"]) if f != path]
        if not files:
            conn.execute("DELETE FROM app_rule_fixes WHERE repo_id = ? AND rule_id = ?", (repo_id, row["rule_id"]))
        elif len(files) != len(json.loads(row["files"])):
            conn.execute("UPDATE app_rule_fixes SET files = ? WHERE repo_id = ? AND rule_id = ?", (json.dumps(files), repo_id, row["rule_id"]))


def reapply(conn: sqlite3.Connection, ws: Workspace, branch: str) -> Reapplied:
    """Vuelve a aplicar los cambios de la app sobre el clon recién descargado (ver el docstring del módulo)."""
    out = Reapplied()
    for row in changes(conn, ws.repo_id):
        path = row["path"]
        if row["branch"] != branch:
            status = OTRA_RAMA
            out.other_branch.append(path)
        else:
            try:
                current = ws.read(path)
            except ApiError:
                current = None  # se borró o ya no es texto en GitHub
            if current == row["content"]:
                conn.execute("DELETE FROM app_changes WHERE repo_id = ? AND path = ?", (ws.repo_id, path))
                _drop_rule_files(conn, ws.repo_id, path)
                out.merged.append(path)
                continue
            if current == row["base"]:
                ws.write(path, row["content"], backup=False)
                status = APLICADO
                out.applied.append(path)
            else:
                status = CONFLICTO
                out.conflicts.append(path)
        conn.execute("UPDATE app_changes SET status = ? WHERE repo_id = ? AND path = ?", (status, ws.repo_id, path))
    conn.commit()
    return out


def forget(conn: sqlite3.Connection, repo_id: str, path: str) -> sqlite3.Row | None:
    """Deja de seguir el cambio de `path` (y lo quita de las reglas corregidas). Devuelve el cambio que había."""
    row = conn.execute("SELECT * FROM app_changes WHERE repo_id = ? AND path = ?", (repo_id, path)).fetchone()
    if row is not None:
        conn.execute("DELETE FROM app_changes WHERE repo_id = ? AND path = ?", (repo_id, path))
        _drop_rule_files(conn, repo_id, path)
        conn.commit()
    return row


def pending_rule_fixes(conn: sqlite3.Connection, repo_id: str, since: str | None) -> list[sqlite3.Row]:
    """Reglas corregidas en la app después del último análisis (`since` = su fecha): todavía no se comprueban."""
    rows = conn.execute("SELECT * FROM app_rule_fixes WHERE repo_id = ? ORDER BY rule_id", (repo_id,)).fetchall()
    return [r for r in rows if since is None or r["created_at"] > since]


def patch(rows: list[sqlite3.Row]) -> str:
    """Diff unificado (se aplica con `git apply`) de la versión original a la guardada de cada archivo."""
    out: list[str] = []
    for row in rows:
        diff = list(difflib.unified_diff(row["base"].splitlines(keepends=True), row["content"].splitlines(keepends=True), f"a/{row['path']}", f"b/{row['path']}"))
        if not diff:
            continue
        out.append(f"diff --git a/{row['path']} b/{row['path']}\n")
        for line in diff:
            # La última línea sin salto: se marca como hace git, para que el parche se pueda aplicar
            out.append(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n")
    return "".join(out)
