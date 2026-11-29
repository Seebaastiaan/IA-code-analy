"""
Reglas propuestas para repos sin requisitos (docs/AGENTE_REGLAS_SIN_DOCUMENTO.md): giro adivinado con el mapa, reglas de la
IA con la pregunta de confirmación, «No» que quita la regla (y no regresa) y los endpoints de la tarjeta de Configuración.
"""

from pathlib import Path

import pytest

from app.analyses import mapa, reglas
from app.analyses.workspace import Workspace
from app.assistant import router as assistant_router
from app.assistant.llm import Answer
from app.projects import reglas_propuestas as propuestas
from app.projects import reglas_respuestas as respuestas
from tests.test_analysis import URL, wait_done

SEED = Path(__file__).resolve().parents[1] / "seed_data"

RESPUESTA = {
    "reglas": [
        {
            "tema": "Citas", "titulo": "Un profesional no tiene dos citas que se empalmen", "descripcion": "Ni en parte.",
            "severidad": "alta", "tipo": "datos", "origen": "paquete",
            "escenarios": [{"dado": "una cita de 10:00 a 11:00 con Laura", "cuando": "otro cliente pide a Laura a las 10:30", "entonces": "se rechaza"}],
            "dudas": [],
        },
        {
            "tema": "Permisos y cuentas", "titulo": "Un cliente solo ve sus propias citas", "descripcion": "Lo ajeno responde 404.",
            "severidad": "alta", "tipo": "permisos", "origen": "crud",
            "escenarios": [{"dado": "una cita de Ana", "cuando": "Beto la pide", "entonces": "recibe 404"}], "dudas": [],
        },
        {
            "tema": "Citas", "titulo": "Se reserva con al menos 2 horas de anticipación", "descripcion": "Antes se rechaza.",
            "severidad": "media", "tipo": "datos", "origen": "paquete",
            "escenarios": [{"dado": "son las 8:00", "cuando": "se pide a las 9:00", "entonces": "se rechaza"}],
            "dudas": ["¿Se reserva con al menos 2 horas de anticipación? (Sí = a 1 h se rechaza; No = hay que poner el plazo)"],
        },
        {"tema": "Citas", "titulo": "La recepción llama a quien no vino", "descripcion": "Cada día.", "severidad": "baja", "tipo": "proceso", "origen": "crud",
         "escenarios": [], "dudas": []},
    ]
}

APP = '''from flask import Flask

app = Flask(__name__)


@app.post("/citas")
def crear_cita():
    return {}


@app.get("/citas/<int:cita_id>")
def ver_cita(cita_id):
    return {}
'''


class FakeLLM:
    def __init__(self, reply: dict) -> None:
        self.reply = reply
        self.prompts: list[str] = []

    def answer(self, system, turns, schema, on_delta=None) -> Answer:
        self.prompts.append(turns[0].text)
        return Answer(self.reply, "GPT-6 Luna")

    def embed(self, texts, task="RETRIEVAL_DOCUMENT"):
        raise RuntimeError("sin embeddings en las pruebas")


# ─── Giro y propuesta, sin API ───


@pytest.mark.parametrize(("repo", "giro"), [("reservas_demo", ["citas"]), ("inventario_demo", ["inventario"])])
def test_el_giro_sale_de_los_nombres_del_proyecto(repo, giro):
    mp = mapa.build(SEED / repo)
    assert propuestas.guess(mp) == giro and propuestas.unsupported(mp) is None
    assert propuestas.charges_money(mp)


def test_sin_nombres_conocidos_el_giro_es_otro():
    assert propuestas.guess(mapa.ProjectMap(framework="flask")) == ["otro"]
    assert propuestas.unsupported(mapa.ProjectMap()) is not None


def test_a_la_ia_solo_le_llegan_nombres_no_lo_que_el_codigo_valida():
    mp = mapa.build(SEED / "reservas_demo")
    text = propuestas.summary(mp)
    assert "Cita:" in text and "cliente_id → usuarios" in text
    # Lo que el código ya hace (obligatorio, único, valores por defecto) no se le da: sería copiar el código
    assert all(word not in text.lower() for word in ("unique", "required", "obligatorio", "default"))
    # Ni qué rol entra a cada ruta: los permisos saldrían copiados del código
    assert "- POST /citas" in text.splitlines() and "roles: cliente, recepcion" not in text and "con sesión" not in text


def test_cada_regla_propuesta_entra_con_la_pregunta_de_confirmacion():
    llm = FakeLLM(RESPUESTA)
    mp = mapa.build(SEED / "reservas_demo")
    out = propuestas.propose(llm, "Reservas", mp, propuestas.default_proposal(mp))
    rs = reglas.parse(out.content)
    # La de proceso no se propone; las de un mismo tema quedan seguidas
    assert [r.topic for r in rs.rules] == ["Citas", "Citas", "Permisos y cuentas"]
    assert all(r.origin == "propuesta" and r.unconfirmed and r.doubts[0] == reglas.CONFIRM_DOUBT and r.status == "borrador" for r in rs.rules)
    assert rs.rules[1].doubts[1].startswith("¿Se reserva con al menos 2 horas")
    assert {r.source for r in rs.rules} == {"Propuesta · Giro del sistema", "Propuesta · Base CRUD"}
    assert rs.proposal == reglas.Proposal(("citas",), ("cliente", "recepcion", "admin"), True, False)
    # Al prompt van el paquete del giro elegido y no los de otros giros
    assert "Un recurso (persona, sala, cancha)" in llm.prompts[0] and "El stock nunca baja de 0" not in llm.prompts[0]


def test_preparar_todo_no_aprueba_sola_una_regla_sin_confirmar():
    mp = mapa.build(SEED / "reservas_demo")
    rs = reglas.parse(propuestas.propose(FakeLLM(RESPUESTA), "Reservas", mp, propuestas.default_proposal(mp)).content)
    # El paso 1 de «Preparar todo» aprueba solo las reglas en borrador sin dudas
    assert [r.id for r in rs.rules if r.status == "borrador" and not r.doubts] == []


# ─── Memoria: «No» quita la regla y no regresa ───


def _proposed() -> str:
    mp = mapa.build(SEED / "reservas_demo")
    return propuestas.propose(FakeLLM(RESPUESTA), "Reservas", mp, propuestas.default_proposal(mp)).content


def test_no_aplica_quita_la_regla_y_si_aplica_solo_cierra_la_pregunta():
    text = _proposed()
    first, second = reglas.parse(text).rules[:2]
    text, removed = respuestas.close(text, first, reglas.CONFIRM_DOUBT, "no")
    assert removed and first.id not in {r.id for r in reglas.parse(text).rules}
    text, removed = respuestas.close(text, second, reglas.CONFIRM_DOUBT, "si")
    rule = next(r for r in reglas.parse(text).rules if r.id == second.id)
    # Sí aplica no deja una nota en la descripción: solo queda la duda del número
    assert not removed and not rule.unconfirmed and rule.description == second.description and len(rule.doubts) == 1


def test_lo_que_el_equipo_quito_no_regresa_al_volver_a_proponer():
    memory = [{"title": "Un profesional no tiene dos citas que se empalmen", "question": reglas.CONFIRM_DOUBT, "answer": "no"}]
    text, messages = respuestas.apply(_proposed(), memory)
    titles = [r.title for r in reglas.parse(text).rules]
    assert "Un profesional no tiene dos citas que se empalmen" not in titles and len(titles) == 2
    assert "no aplica a tu sistema" in messages[0]


def test_la_confirmacion_no_se_contesta_por_un_titulo_parecido():
    # «Un cliente…» y «Un profesional…» se parecen mucho y son reglas distintas
    memory = [{"title": "Un cliente no tiene dos citas que se empalmen", "question": reglas.CONFIRM_DOUBT, "answer": "no"}]
    text, _ = respuestas.apply(_proposed(), memory)
    assert len(reglas.parse(text).rules) == 3


# ─── API ───


@pytest.fixture
def rid(client, settings) -> str:
    repo_id = wait_done(client, client.post("/api/analyze", json={"url": URL}).json()["job_id"])["repo_id"]
    (Workspace(settings, repo_id).root / "servidor.py").write_text(APP, encoding="utf-8")
    return repo_id


@pytest.fixture
def llm(client):
    fake = FakeLLM(RESPUESTA)
    client.app.dependency_overrides[assistant_router.get_llm] = lambda: fake
    yield fake
    client.app.dependency_overrides.pop(assistant_router.get_llm, None)


def test_la_tarjeta_trae_los_giros_y_lo_que_supone_el_programa(client, rid):
    body = client.get(f"/api/projects/{rid}/reglas/propuesta").json()
    assert {"key": "citas", "label": "Citas y reservas", "emoji": "📅"} in body["services"]
    assert body["current"]["services"] == ["citas"] and body["current"]["confirmed"] is False


def test_proponer_confirmar_y_quitar(client, rid, llm):
    body = client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["citas"], "roles": ["cliente"], "charges": True}).json()
    assert body["messages"][0] == "Te propuse 3 reglas"
    rules = body["uploaded"]["rules"]
    assert body["uploaded"]["proposal"] == {"services": ["citas"], "roles": ["cliente"], "charges": True, "confirmed": True}
    assert all(r["unconfirmed"] and r["origin"] == "propuesta" for r in rules) and rules[0]["topic"] == "Citas"

    # «Sí, todas aplican» en el tema Citas; «No aplica» en la otra
    citas = [r["id"] for r in rules if r["topic"] == "Citas"]
    body = client.post(f"/api/projects/{rid}/reglas/confirmar", json={"ids": citas, "answer": "si"}).json()
    assert body["messages"] == ["2 reglas confirmadas"]
    body = client.post(f"/api/projects/{rid}/reglas/confirmar", json={"ids": ["RN-003"], "answer": "no"}).json()
    assert body["messages"] == ["1 regla quitada"] and [r["id"] for r in body["uploaded"]["rules"]] == citas
    # La que no tiene más dudas ya se puede aprobar; la del número todavía no
    left = {r["id"]: r for r in body["uploaded"]["rules"]}
    assert left["RN-001"]["doubts"] == [] and len(left["RN-002"]["doubts"]) == 1

    # Mismo giro: solo se marca confirmado, sin llamar otra vez a la IA
    calls = len(llm.prompts)
    client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["citas"], "roles": ["cliente"], "charges": True})
    assert len(llm.prompts) == calls

    # Otro giro: se vuelve a proponer; la quitada no regresa y las confirmadas siguen confirmadas
    body = client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["citas", "cobros"], "roles": ["cliente"], "charges": True}).json()
    titles = {r["title"]: r for r in body["uploaded"]["rules"]}
    assert "Un cliente solo ve sus propias citas" not in titles
    assert not titles["Un profesional no tiene dos citas que se empalmen"]["unconfirmed"]


def test_contestar_la_confirmacion_desde_las_dudas_tambien_quita_la_regla(client, rid, llm):
    client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["citas"]})
    body = client.post(f"/api/projects/{rid}/reglas/RN-001/respuesta", json={"doubt": reglas.CONFIRM_DOUBT, "answer": "no"}).json()
    assert [r["id"] for r in body["uploaded"]["rules"]] == ["RN-002", "RN-003"]
    # La confirmación solo se contesta con Sí o No
    assert client.post(f"/api/projects/{rid}/reglas/RN-002/respuesta", json={"doubt": reglas.CONFIRM_DOUBT, "answer": "quizá"}).status_code == 422


def test_no_reemplaza_las_reglas_del_equipo(client, rid, llm):
    equipo = '[proyecto]\nnombre = "x"\n\n[[regla]]\nid = "RN-001"\ntitulo = "T"\ndescripcion = "D"\nseveridad = "alta"\n'
    assert client.put(f"/api/projects/{rid}/reglas", json={"content": equipo}).status_code == 200
    res = client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["citas"]})
    assert res.status_code == 409 and llm.prompts == []
    assert client.get(f"/api/projects/{rid}/reglas/propuesta").json()["can_propose"] is False


def test_un_giro_que_no_existe_se_rechaza(client, rid, llm):
    assert client.post(f"/api/projects/{rid}/reglas/propuesta", json={"services": ["magia"]}).status_code == 422
