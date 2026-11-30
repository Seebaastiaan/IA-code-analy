import secrets
import sqlite3
import time

STATE_TTL_S = 10 * 60


class OAuthStates:
    """
    `state` de OAuth emitidos por el backend: se usan una sola vez y vencen en 10 minutos.
    El frontend además comprueba que el `state` que regresa sea el que él inició (anti login-CSRF).
    Viven en SQLite (tabla `oauth_states`): sobreviven a un reinicio y los comparten varios workers.
    """

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def issue(self, privacy_version: str) -> str:
        """Un `state` nuevo, con la versión del aviso de privacidad que la persona aceptó antes de ir a GitHub."""
        state = secrets.token_urlsafe(24)
        now = time.time()
        with self.conn:
            self.conn.execute("DELETE FROM oauth_states WHERE expires_at <= ?", (now,))
            self.conn.execute(
                "INSERT INTO oauth_states (state, expires_at, privacy_version) VALUES (?, ?, ?)", (state, now + STATE_TTL_S, privacy_version)
            )
        return state

    def consume(self, state: str) -> str | None:
        """La versión del aviso aceptada con ese `state` ("" si no traía), o None si el `state` no vale o venció."""
        # DELETE ... RETURNING: un solo uso aunque lleguen dos callbacks a la vez
        with self.conn:
            row = self.conn.execute("DELETE FROM oauth_states WHERE state = ? RETURNING expires_at, privacy_version", (state,)).fetchone()
        if row is None or row["expires_at"] <= time.time():
            return None
        return row["privacy_version"] or ""
