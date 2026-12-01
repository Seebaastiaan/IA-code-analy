"""
Inicio de sesión con GitHub. La cuenta de GitHub es la cuenta de la app: el primer login crea el
usuario y cada login renueva el token de GitHub guardado (cifrado) para listar y clonar sus repos.
La sesión de la app es un token firmado con HMAC (SECRET_KEY) que el frontend envía como Bearer.
"""

import base64
import hashlib
import hmac
import json
import secrets
import sqlite3
import time
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel

from app.config import Settings, get_settings
from app.db import get_db
from app.errors import ApiError
from app.github.client import GithubAuthError, GithubError, GithubUser
from app.github.deps import Client, States, Store
from app.privacidad import PRIVACY_VERSION, PrivacyNotice, notice

TOKEN_TTL_S = 30 * 86_400


class Team(BaseModel):
    name: str
    members: int


class User(BaseModel):
    id: str
    name: str
    initials: str
    email: str
    team: Team
    login: str
    avatar_url: str | None


class AuthorizeRequest(BaseModel):
    # La versión del aviso de privacidad que la persona aceptó en la pantalla de inicio de sesión
    privacy_notice: str | None = None


class AuthorizeResponse(BaseModel):
    url: str
    state: str


class CallbackRequest(BaseModel):
    code: str
    state: str


class LoginResponse(BaseModel):
    token: str
    user: User


# ───────────────────────── Tokens de sesión ─────────────────────────


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(payload: str, key: str) -> str:
    return _b64(hmac.new(key.encode(), payload.encode(), hashlib.sha256).digest())


def issue_token(user_id: str, settings: Settings) -> str:
    # `pv`: versión del aviso de privacidad aceptada al entrar (si el aviso cambia, la sesión vence)
    payload = _b64(json.dumps({"sub": user_id, "exp": int(time.time()) + TOKEN_TTL_S, "pv": PRIVACY_VERSION}).encode())
    return f"{payload}.{_sign(payload, settings.secret_key)}"


def current_user_id(authorization: str | None = Header(default=None), settings: Settings = Depends(get_settings)) -> str:
    """Id del usuario de la sesión; 401 si falta el token, está alterado o venció."""
    scheme, _, token = (authorization or "").partition(" ")
    payload, _, signature = token.partition(".")
    if scheme.lower() != "bearer" or not payload or not hmac.compare_digest(signature, _sign(payload, settings.secret_key)):
        raise ApiError(401, "unauthorized", "Inicia sesión para continuar")
    data = json.loads(_unb64(payload))
    if data["exp"] < time.time():
        raise ApiError(401, "session_expired", "Tu sesión expiró")
    if data.get("pv") != PRIVACY_VERSION:
        raise ApiError(401, "privacy_outdated", "Hay un aviso de privacidad nuevo: vuelve a entrar para leerlo y aceptarlo")
    return data["sub"]


# ───────────────────────── Usuarios ─────────────────────────


def _initials(name: str) -> str:
    parts = name.replace("-", " ").replace("_", " ").split()
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def user_view(conn: sqlite3.Connection, row: sqlite3.Row) -> User:
    # Import local: app.teams depende de app.analysis, que a su vez usa este módulo
    from app.teams.store import membership

    team_id = membership(conn, row["id"])["team_id"]
    team = conn.execute("SELECT name FROM teams WHERE id = ?", (team_id,)).fetchone()
    count = conn.execute("SELECT COUNT(*) FROM team_members WHERE team_id = ?", (team_id,)).fetchone()[0]
    return User(
        id=row["id"],
        name=row["name"],
        initials=_initials(row["name"]),
        email=row["email"],
        team=Team(name=team["name"], members=count),
        login=row["login"],
        avatar_url=row["avatar_url"],
    )


def upsert_user(conn: sqlite3.Connection, gh: GithubUser) -> sqlite3.Row:
    """Crea el usuario la primera vez que entra y actualiza su perfil en cada login."""
    name = gh.name or gh.login
    conn.execute(
        """INSERT INTO users (id, github_id, login, name, email, avatar_url) VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(github_id) DO UPDATE SET login = excluded.login, name = excluded.name,
           email = excluded.email, avatar_url = excluded.avatar_url""",
        (f"u{secrets.token_hex(6)}", gh.id, gh.login, name, gh.email or "", gh.avatar_url),
    )
    conn.commit()
    return conn.execute("SELECT * FROM users WHERE github_id = ?", (gh.id,)).fetchone()


# ───────────────────────── Rutas ─────────────────────────

router = APIRouter(prefix="/api/auth", tags=["auth"])


def privacy_not_accepted() -> ApiError:
    return ApiError(428, "privacy_not_accepted", "Para entrar primero lee y acepta el aviso de privacidad")


@router.get("/privacy", response_model=PrivacyNotice)
def privacy_notice(settings: Settings = Depends(get_settings)) -> PrivacyNotice:
    """Versión vigente del aviso de privacidad y las empresas de IA a las que se mandan datos (pública: va antes del login)."""
    return notice(settings)


@router.post("/github/authorize", response_model=AuthorizeResponse)
def github_authorize(client: Client, states: States, body: AuthorizeRequest | None = None) -> AuthorizeResponse:
    """Sin aceptar la versión vigente del aviso de privacidad no se puede ir a GitHub (aunque se llame a la API directo)."""
    if body is None or body.privacy_notice != PRIVACY_VERSION:
        raise privacy_not_accepted()
    state = states.issue(PRIVACY_VERSION)
    return AuthorizeResponse(url=client.authorize_url(state), state=state)


@router.post("/github/callback", response_model=LoginResponse)
async def github_callback(
    body: CallbackRequest, client: Client, store: Store, states: States, conn: sqlite3.Connection = Depends(get_db), settings: Settings = Depends(get_settings)
) -> LoginResponse:
    accepted = states.consume(body.state)
    if accepted is None:
        raise ApiError(400, "invalid_state", "El inicio de sesión expiró o no es válido. Vuelve a intentarlo.")
    # El `state` se pidió sin aceptar el aviso vigente (o con una versión anterior)
    if accepted != PRIVACY_VERSION:
        raise privacy_not_accepted()
    try:
        grant = await client.exchange_code(body.code)
        gh = await client.get_user(grant.access_token)
    except GithubError as exc:
        raise ApiError(400, "github_oauth_failed", str(exc)) from exc
    except (GithubAuthError, httpx.HTTPError) as exc:
        raise ApiError(502, "github_unavailable", "No se pudo completar el inicio de sesión con GitHub") from exc
    row = upsert_user(conn, gh)
    conn.execute(
        "UPDATE users SET privacy_version = ?, privacy_accepted_at = ? WHERE id = ?",
        (PRIVACY_VERSION, datetime.now(UTC).isoformat().replace("+00:00", "Z"), row["id"]),
    )
    conn.commit()
    store.save(row["id"], gh.login, gh.avatar_url, grant.access_token, grant.scope)
    return LoginResponse(token=issue_token(row["id"], settings), user=user_view(conn, row))


@router.get("/me", response_model=User)
def me(user_id: str = Depends(current_user_id), conn: sqlite3.Connection = Depends(get_db)) -> User:
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise ApiError(401, "unauthorized", "Inicia sesión para continuar")
    return user_view(conn, row)


@router.post("/logout", status_code=204)
def logout() -> Response:
    # Los tokens de sesión no tienen estado en el servidor: el frontend los descarta.
    return Response(status_code=204)
