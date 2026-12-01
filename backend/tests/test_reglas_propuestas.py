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


ODOO_VENTAS = '''
from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    intentos_timbrado = fields.Integer(default=0)
    partner_factura_id = fields.Many2one("res.partner", required=True)


class ColaPedidos(models.Model):
    _name = "meli.order.queue"

    name = fields.Char(required=True)
    state = fields.Selection([("nuevo", "Nuevo"), ("hecho", "Hecho")])
    order_id = fields.Many2one(comodel_name="sale.order")


class Asistente(models.TransientModel):
    _name = "meli.import.wizard"

    archivo = fields.Binary()
'''

ODOO_STOCK = '''
from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = ["sale.order", "mail.thread"]

    pack_id = fields.Char()
'''


def test_repo_de_odoo_se_le_proponen_reglas_y_avisa_que_no_escribe_las_pruebas(tmp_path):
    # Módulos de Odoo: no es FastAPI/Flask/Django, pero sus modelos alcanzan para proponer (antes se bloqueaba)
    for folder, source in (("ventas_mx", ODOO_VENTAS), ("stock_pack", ODOO_STOCK)):
        (tmp_path / folder / "models").mkdir(parents=True)
        (tmp_path / folder / "__manifest__.py").write_text("{'name': 'x', 'depends': ['sale']}", encoding="utf-8")
        (tmp_path / folder / "models" / "pedidos.py").write_text(source, encoding="utf-8")
    mp = mapa.build(tmp_path)
    assert mp.framework is None

    # `sale.order` se extiende en dos módulos: un solo modelo con los campos de ambos; los asistentes no cuentan
    models = {m.name: m for m in mp.models}
    assert set(models) == {"sale.order", "meli.order.queue"} and all(m.kind == "odoo" for m in models.values())
    assert sorted(f.name for f in models["sale.order"].fields) == ["intentos_timbrado", "pack_id", "partner_factura_id"]
    queue = {f.name: f for f in models["meli.order.queue"].fields}
    assert queue["name"].required and queue["state"].type == "Selection" and queue["order_id"].foreign_key == "sale.order"

    assert propuestas.unsupported(mp) is None
    assert "Odoo" in propuestas.limits(mp) and "pruebas" in propuestas.limits(mp)
    text = propuestas.summary(mp)
    assert "Framework: Odoo" in text and "partner_factura_id → res.partner" in text
    # Solo nombres: ni obligatorios ni valores por defecto
    assert "required" not in text and "default" not in text

    # Con FastAPI/Flask/Django no hay límites
    assert propuestas.limits(mapa.build(SEED / "reservas_demo")) is None


def test_a_la_ia_solo_le_llegan_nombres_no_lo_que_el_codigo_valida():
    mp = mapa.build(SEED / "reservas_demo")
    text = propuestas.summary(mp)
    assert "Cita:" in text and "cliente_id → usuarios" in text
    # Lo que el código ya hace (obligatorio, único, valores por defecto) no se le da: sería copiar el código
    assert all(word not in text.lower() for word in ("unique", "required", "obligatorio", "default"))
    # Ni qué rol entra a cada ruta: los permisos saldrían copiados del código
    assert "- POST /citas" in text.splitlines() and "roles: cliente, recepcion" not in text and "con sesión" not in text


def test_las_tablas_de_sql_a_mano_le_dicen_a_la_ia_de_que_trata_el_sistema(tmp_path):
    """CRUD-app: sin ORM, la IA solo veía «/add» y «/update/{id}» y no proponía nada."""
    (tmp_path / "requirements.txt").write_text("flask\n", encoding="utf-8")
    (tmp_path / "app.py").write_text(
        "import sqlite3\nfrom flask import Flask\napp = Flask(__name__)\n"
        "sqlite3.connect('s.db').execute('CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, email TEXT, course TEXT)')\n"
        "@app.route('/add', methods=['POST'])\ndef add():\n    return ''\n",
        encoding="utf-8",
    )
    mp = mapa.build(tmp_path)
    text = propuestas.summary(mp)
    assert "- students: id, name, email, course" in text
    # Lo que la tabla ya exige (NOT NULL, UNIQUE) tampoco se le da
    assert all(word not in text.lower() for word in ("unique", "not null", "obligatorio"))
    assert propuestas.guess(mp) == ["escuela"]


def test_sin_reglas_dice_por_que():
    sin_datos = mapa.ProjectMap(framework="flask", endpoints=[mapa.Endpoint("POST", "/add", "app:add", "app.py", 1)])
    assert "No encontré qué datos guarda tu proyecto" in propuestas.why_no_rules(sin_datos)
    con_datos = mapa.ProjectMap(framework="flask", models=[mapa.Model("students", "students", "sql", "app.py", 1)])
    assert "La IA no encontró reglas" in propuestas.why_no_rules(con_datos)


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


# ─── Camino externo: docs/Requisitos_propuestos.md (§5.9) ───

PROPUESTO_MD = """# Requisitos propuestos · Spa Laura

> Propuesto por un agente de IA porque el repo no traía requisitos. Hay que confirmarlo.
> Giro: Citas y reservas, cobros

## 1. Citas

### 1.1 Un profesional no tiene dos citas que se empalmen
No se agenda a un profesional en dos citas cuyo horario se empalme, aunque sea en parte.
Ejemplo: dado una cita de 10:00 a 11:00 con Laura, cuando otro cliente pide a Laura a las 10:30, entonces se rechaza.
Origen: Paquete citas
Tipo: datos · Gravedad: alta

### 1.2 Se reserva con al menos 2 horas de anticipación
Una cita pedida con menos de 2 horas se rechaza.
Ejemplo: dado que son las 8:00, cuando se pide una cita a las 9:00, entonces se rechaza.
Origen: Paquete citas
Pregunta: ¿Se reserva con al menos 2 horas de anticipación? (Sí = a 1 h se rechaza; No = hay que poner el plazo correcto)        ← solo si falta un dato

## 2. Permisos y cuentas

### 2.1 Un cliente solo ve sus propias citas
Lo ajeno responde como si no existiera (404).
Ejemplo: dado una cita de Ana, cuando Beto la pide, entonces recibe 404.
Origen: Base CRUD
Tipo: permisos

### 2.2 Recepción llama a quien no vino
Cada día.
Tipo: proceso
"""


def test_el_documento_propuesto_se_detecta_y_un_documento_del_equipo_gana():
    from app.projects import reglas_importar as importar

    blobs = {"docs/Requisitos_propuestos.md": 900, "README.md": 50, "docs/guia.md": 40, "docs/Manual.pdf": 30}
    # Solo ese Markdown cuenta; va antes que cualquier PDF de docs/ sin nombre de requisitos
    assert importar.find_documents(blobs) == ["docs/Requisitos_propuestos.md", "docs/Manual.pdf"]
    # Un documento de requisitos del equipo va primero: es el que el análisis usa solo
    assert importar.find_documents({**blobs, "docs/Requisitos.pdf": 10})[0] == "docs/Requisitos.pdf"
    assert importar.kind_of("docs/requisitos-propuestos.md") == importar.MARKDOWN
    with pytest.raises(importar.DocumentError):
        importar.kind_of("docs/guia.md")


def test_el_documento_propuesto_se_lee_sin_ia_y_cada_regla_espera_su_confirmacion():
    from app.projects import reglas_importar as importar

    class SinIA:
        def answer(self, *args, **kwargs):
            raise AssertionError("el documento propuesto no se manda a la IA")

    out = importar.extract(SinIA(), "Spa", "docs/Requisitos_propuestos.md", PROPUESTO_MD.encode())
    rs = reglas.parse(out.content)
    # La de proceso (la hace una persona) no entra
    assert out.count == 3 and [r.title for r in rs.rules] == [
        "Un profesional no tiene dos citas que se empalmen", "Se reserva con al menos 2 horas de anticipación", "Un cliente solo ve sus propias citas",
    ]
    assert all(r.origin == "propuesta" and r.unconfirmed and r.doubts[0] == reglas.CONFIRM_DOUBT and r.status == "borrador" for r in rs.rules)
    first, second, third = rs.rules
    assert (first.topic, first.tipo, first.severity, first.source) == ("Citas", "datos", "alta", "Propuesta · Giro del sistema")
    assert first.scenarios[0].given == "una cita de 10:00 a 11:00 con Laura" and first.scenarios[0].then == "se rechaza"
    # La pregunta del dato que falta queda después de la de confirmación, sin la flecha del formato
    assert second.doubts[1] == "¿Se reserva con al menos 2 horas de anticipación? (Sí = a 1 h se rechaza; No = hay que poner el plazo correcto)"
    assert second.severity == "media" and second.tipo is None
    # Sin gravedad escrita, permisos es alta (como en la base CRUD)
    assert (third.topic, third.tipo, third.severity, third.source) == ("Permisos y cuentas", "permisos", "alta", "Propuesta · Base CRUD")
    # El giro lo escribió quien preparó el documento: no se vuelve a preguntar (preguntarlo volvería a proponer con la IA)
    assert rs.proposal == reglas.Proposal(("citas", "cobros"), (), None, True)


def test_un_documento_propuesto_sin_reglas_no_trae_nada():
    from app.projects import reglas_importar as importar

    out = importar.extract(None, "Spa", "docs/Requisitos_propuestos.md", "# Requisitos propuestos\n\nNada todavía.\n".encode())
    assert (out.count, out.content) == (0, "")
    with pytest.raises(importar.DocumentError):
        importar.extract(None, "Spa", "docs/Requisitos_propuestos.md", b"\xff\xfe no es utf-8 \xff")


def _con_documento_propuesto(settings, rid) -> None:
    docs = Workspace(settings, rid).root / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "Requisitos_propuestos.md").write_text(PROPUESTO_MD, encoding="utf-8")


def test_del_documento_propuesto_salen_reglas_que_se_confirman_en_la_app(client, settings, rid, llm):
    _con_documento_propuesto(settings, rid)
    assert client.get(f"/api/projects/{rid}/reglas").json()["documents"] == ["docs/Requisitos_propuestos.md"]
    # «Sacar reglas de Requisitos_propuestos.md», el botón de siempre: sin llamar a la IA
    res = client.post("/api/reglas/importar", json={"project_id": rid, "path": "docs/Requisitos_propuestos.md"})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["count"] == 3 and llm.prompts == [] and body["validation"]["proposal"]["confirmed"] is True
    saved = client.put(f"/api/projects/{rid}/reglas", json={"content": body["content"]}).json()
    assert all(r["unconfirmed"] and r["origin"] == "propuesta" for r in saved["uploaded"]["rules"])
    assert client.get(f"/api/projects/{rid}/reglas/propuesta").json()["current"]["services"] == ["citas", "cobros"]
    # «Sí, todas aplican» en el tema Citas
    body = client.post(f"/api/projects/{rid}/reglas/confirmar", json={"ids": ["RN-001", "RN-002"], "answer": "si"}).json()
    assert body["messages"] == ["2 reglas confirmadas"]
    assert [r["unconfirmed"] for r in body["uploaded"]["rules"]] == [False, False, True]


def test_al_analizar_toma_el_documento_propuesto_sin_ia(client, settings, rid, monkeypatch):
    from app.projects import reglas_auto

    settings.gemini_api_key = "clave"
    _con_documento_propuesto(settings, rid)
    assert reglas_auto.pending_document(settings, rid) == "docs/Requisitos_propuestos.md"
    fake = FakeLLM(RESPUESTA)
    monkeypatch.setattr(reglas_auto, "LLM", lambda _settings: fake)
    out = reglas_auto.run(settings, rid, "ana/api-pagos", None, "docs/Requisitos_propuestos.md")
    assert out.saved and "tomé 3 reglas propuestas de docs/Requisitos_propuestos.md" in out.line and fake.prompts == []
    uploaded = client.get(f"/api/projects/{rid}/reglas").json()["uploaded"]
    assert uploaded["valid"] and len(uploaded["rules"]) == 3 and all(r["unconfirmed"] for r in uploaded["rules"])
