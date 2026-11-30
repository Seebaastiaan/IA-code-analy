import sqlite3

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import create_app
from tests.conftest import AUTHORIZE, GH_TOKEN, login


def test_authorize_devuelve_url_y_state(anon):
    body = anon.post("/api/auth/github/authorize", json=AUTHORIZE).json()
    assert "client_id=cid" in body["url"]
    assert f"state={body['state']}" in body["url"]


def test_login_crea_usuario_y_guarda_token_cifrado(anon, settings):
    body = login(anon)
    assert body["user"]["login"] == "ana"
    assert body["user"]["name"] == "Ana López"
    assert body["user"]["initials"] == "AL"
    assert body["user"]["email"] == "ana@correo.dev"
    assert anon.get("/api/auth/me").json()["id"] == body["user"]["id"]

    raw = sqlite3.connect(settings.database_path).execute("SELECT token_enc FROM github_accounts").fetchone()[0]
    assert GH_TOKEN not in raw
    assert Fernet(settings.token_encryption_key).decrypt(raw.encode()).decode() == GH_TOKEN


def test_segundo_login_reutiliza_el_usuario(anon, fake):
    first = login(anon)["user"]["id"]
    fake.user.name = "Ana L."
    second = login(anon)["user"]
    assert second["id"] == first
    assert second["name"] == "Ana L."


def test_state_invalido_o_reutilizado(anon):
    res = anon.post("/api/auth/github/callback", json={"code": "buen-code", "state": "inventado"})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "invalid_state"

    state = anon.post("/api/auth/github/authorize", json=AUTHORIZE).json()["state"]
    assert anon.post("/api/auth/github/callback", json={"code": "buen-code", "state": state}).status_code == 200
    assert anon.post("/api/auth/github/callback", json={"code": "buen-code", "state": state}).status_code == 400


def test_code_rechazado_por_github(anon):
    state = anon.post("/api/auth/github/authorize", json=AUTHORIZE).json()["state"]
    res = anon.post("/api/auth/github/callback", json={"code": "malo", "state": state})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "github_oauth_failed"


def test_rutas_privadas_requieren_sesion(anon):
    assert anon.get("/api/auth/me").status_code == 401
    assert anon.get("/api/repos").json()["error"]["code"] == "unauthorized"


def test_token_alterado_rechazado(client):
    token = client.headers["Authorization"].removeprefix("Bearer ")
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}x"}).status_code == 401


def test_body_invalido_usa_formato_de_error(anon):
    res = anon.post("/api/auth/github/callback", json={"code": "x"})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "invalid_request"


def test_sin_oauth_app_configurada(settings):
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings.model_copy(update={"github_client_id": ""})
    res = TestClient(app).post("/api/auth/github/authorize")
    assert res.status_code == 503
    assert res.json()["error"]["code"] == "github_not_configured"


def test_state_vencido(anon, settings):
    from app.db import connect

    state = anon.post("/api/auth/github/authorize", json=AUTHORIZE).json()["state"]
    conn = connect(settings.database_path)
    conn.execute("UPDATE oauth_states SET expires_at = 0 WHERE state = ?", (state,))
    conn.commit()
    res = anon.post("/api/auth/github/callback", json={"code": "buen-code", "state": state})
    assert res.status_code == 400 and res.json()["error"]["code"] == "invalid_state"


# ─── Aviso de privacidad (app.privacidad) ───


def test_el_aviso_nombra_a_los_proveedores_de_ia_configurados(anon, settings):
    from app.privacidad import PRIVACY_VERSION

    # Sin claves: la cadena completa que usaría la app
    body = anon.get("/api/auth/privacy").json()
    assert body["version"] == PRIVACY_VERSION
    assert [(p["company"], p["role"]) for p in body["providers"]] == [("OpenAI", "principal"), ("Google (Gemini)", "respaldo"), ("Groq", "respaldo")]
    assert body["providers"][0]["models"] == ["GPT-6 Luna"]
    # Con claves: solo los que de verdad reciben datos, en el orden en que se usan
    settings.gemini_api_key = "g"
    settings.groq_api_key = "q"
    providers = anon.get("/api/auth/privacy").json()["providers"]
    assert [(p["company"], p["role"]) for p in providers] == [("Google (Gemini)", "principal"), ("Groq", "respaldo")]


def test_sin_aceptar_el_aviso_no_se_puede_iniciar_sesion(anon):
    for body in (None, {}, {"privacy_notice": "aviso-privacidad-v0"}):
        res = anon.post("/api/auth/github/authorize", json=body)
        assert res.status_code == 428 and res.json()["error"]["code"] == "privacy_not_accepted"


def test_un_state_pedido_sin_aceptar_el_aviso_no_crea_sesion(anon, settings):
    from app.db import connect

    # Un state de antes del aviso (o metido a mano en la base) no sirve para entrar
    conn = connect(settings.database_path)
    conn.execute("INSERT INTO oauth_states (state, expires_at) VALUES ('viejo', 9999999999)")
    conn.commit()
    res = anon.post("/api/auth/github/callback", json={"code": "buen-code", "state": "viejo"})
    assert res.status_code == 428 and res.json()["error"]["code"] == "privacy_not_accepted"
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_al_entrar_queda_registrado_que_version_acepto_y_cuando(anon, settings):
    from app.privacidad import PRIVACY_VERSION

    login(anon)
    row = sqlite3.connect(settings.database_path).execute("SELECT privacy_version, privacy_accepted_at FROM users").fetchone()
    assert row[0] == PRIVACY_VERSION and row[1].endswith("Z")


def test_si_cambia_el_aviso_la_sesion_anterior_vence(client, monkeypatch):
    from app import auth

    assert client.get("/api/auth/me").status_code == 200
    monkeypatch.setattr(auth, "PRIVACY_VERSION", "aviso-privacidad-v2")
    res = client.get("/api/auth/me")
    assert res.status_code == 401 and res.json()["error"]["code"] == "privacy_outdated"
