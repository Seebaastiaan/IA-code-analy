"""Comparativa: GET /api/repos/{id}/analyses y POST /api/diff (sobre los 4 análisis de app.seed)."""

import pytest

from app.seed import seed
from tests.conftest import login


@pytest.fixture
def repo_id(client, settings) -> str:
    return seed("ana", settings)


@pytest.fixture
def ids(client, repo_id) -> list[str]:
    """Ids de los análisis, del más reciente (#4) al más antiguo (#1)."""
    return [o["id"] for o in client.get(f"/api/repos/{repo_id}/analyses").json()]


def diff(client, base: str, target: str):
    return client.post("/api/diff", json={"base": base, "target": target})


def test_opciones_del_mas_reciente_al_mas_antiguo(client, repo_id):
    opts = client.get(f"/api/repos/{repo_id}/analyses").json()
    assert [o["id"] for o in opts] == [f"{repo_id}-{n}" for n in (4, 3, 2, 1)]
    assert opts[0]["label"].startswith("#4 · ") and opts[0]["label"].endswith(" · main")


def test_detecta_resueltos(client, ids):
    res = diff(client, ids[3], ids[0])  # #1 → #4: el seed corrige hallazgos semana a semana
    assert res.status_code == 200
    body = res.json()
    assert body["new"] == []
    assert len(body["resolved"]) > 0
    assert all(f["status"] == "resolved" for f in body["resolved"])
    assert body["b"]["global"] > body["a"]["global"]


def test_es_simetrico(client, ids):
    ida, vuelta = diff(client, ids[3], ids[0]).json(), diff(client, ids[0], ids[3]).json()
    assert sorted((f["tool"], f["rule"], f["file"]) for f in ida["resolved"]) == sorted((f["tool"], f["rule"], f["file"]) for f in vuelta["new"])
    assert vuelta["resolved"] == []
    assert (ida["a"], ida["b"]) == (vuelta["b"], vuelta["a"])


def test_nuevos_llevan_ids_del_reporte_b(client, ids):
    body = diff(client, ids[0], ids[3]).json()  # #4 → #1: lo corregido "reaparece"
    ids_b = {f["id"] for f in client.get(f"/api/report/{ids[3]}").json()["findings"]}
    assert body["new"] and {f["id"] for f in body["new"]} <= ids_b


def test_mismo_analisis_sin_diferencias(client, ids):
    body = diff(client, ids[0], ids[0]).json()
    assert body["new"] == [] and body["resolved"] == [] and body["a"] == body["b"]


def test_scores_iguales_al_reporte(client, ids):
    body = diff(client, ids[1], ids[0]).json()
    assert body["a"] == client.get(f"/api/report/{ids[1]}").json()["scores"]
    assert body["b"] == client.get(f"/api/report/{ids[0]}").json()["scores"]


def test_respeta_reglas_ignoradas(client, repo_id, ids):
    rules = {f["rule"] for f in diff(client, ids[3], ids[0]).json()["resolved"]}
    assert rules
    cfg = client.get(f"/api/projects/{repo_id}/config").json()
    client.put(f"/api/projects/{repo_id}/config", json={**cfg, "ignored": sorted(rules)})
    assert diff(client, ids[3], ids[0]).json()["resolved"] == []


def test_sin_codigo_en_la_respuesta(client, ids):
    body = diff(client, ids[3], ids[0]).json()
    assert all(f["snippet"] is None for f in body["resolved"])


@pytest.mark.parametrize("base", ["no-existe-1", "branch:main", " "])
def test_analisis_inexistente(client, ids, base):
    assert diff(client, base, ids[0]).status_code in (404, 422)


def test_otro_usuario_no_ve_nada(client, anon, fake, repo_id, ids):
    fake.user = fake.user.__class__(id=99, login="beto", name=None, email=None, avatar_url=None)
    login(anon)
    assert anon.get(f"/api/repos/{repo_id}/analyses").status_code == 404
    res = diff(anon, ids[1], ids[0])
    assert res.status_code == 404
    assert "seg" not in res.text


def test_repos_distintos(client, settings, ids):
    # Segundo repo del mismo usuario con un análisis propio
    from app.analyses.models import ReportInput
    from app.analyses.store import AnalysisStore
    from app.db import connect

    conn = connect(settings.database_path)
    store = AnalysisStore(conn)
    user_id = store.repo(ids[0].rsplit("-", 1)[0])["user_id"]
    otro = store.upsert_repo(user_id, "ana/otro", "https://github.com/ana/otro", "main")
    rid, _ = store.save_report(otro, ReportInput(branch="main", commit="abc1234", duration_s=1, coverage_total=80, tests_failed=0, avg_complexity=2))
    conn.close()
    res = diff(client, ids[0], rid)
    assert res.status_code == 422 and res.json()["error"]["code"] == "different_repos"


def test_requiere_sesion(anon):
    assert anon.post("/api/diff", json={"base": "a-1", "target": "a-2"}).status_code == 401


# ─── Reglas de negocio ───


def _set_status(settings, report_id: str, rule_id: str, status: str | None) -> None:
    """Cambia (o quita, con None) el resultado de una regla en un análisis."""
    from app.db import connect

    conn = connect(settings.database_path)
    try:
        if status is None:
            conn.execute("DELETE FROM business_rule_results WHERE report_id = ? AND rule_id = ?", (report_id, rule_id))
        else:
            conn.execute("UPDATE business_rule_results SET status = ? WHERE report_id = ? AND rule_id = ?", (status, report_id, rule_id))
        conn.commit()
    finally:
        conn.close()


def _rule_ids(client, report_id: str) -> list[str]:
    return [r["id"] for r in client.get(f"/api/report/{report_id}/reglas").json()["rules"]]


def test_reglas_sin_cambios(client, ids):
    rules = diff(client, ids[1], ids[0]).json()["rules"]
    assert rules["a_checked"] and rules["b_checked"]
    assert rules["a_total"] == rules["b_total"] > 0
    assert rules["changes"] == []


def test_reglas_que_mejoran_empeoran_aparecen_y_se_quitan(client, settings, ids):
    a, b = ids[1], ids[0]
    first, second, third, fourth = _rule_ids(client, b)[:4]
    _set_status(settings, a, first, "no_cumple")
    _set_status(settings, b, first, "cumple")
    _set_status(settings, a, second, "cumple")
    _set_status(settings, b, second, "no_implementada")
    _set_status(settings, a, third, "prueba_rota")
    _set_status(settings, b, third, "no_cumple")
    _set_status(settings, a, fourth, None)
    rules = diff(client, a, b).json()["rules"]
    kinds = {c["id"]: (c["kind"], c["before"], c["after"]) for c in rules["changes"]}
    assert kinds[first] == ("mejoro", "no_cumple", "cumple")
    assert kinds[second] == ("empeoro", "cumple", "no_implementada")
    assert kinds[third][0] == "otro"
    assert kinds[fourth][0] == "nueva" and kinds[fourth][1] is None
    # Primero lo que empeoró
    assert rules["changes"][0]["id"] == second
    assert rules["a_total"] == rules["b_total"] - 1
    # Al revés, la que era nueva se quitó
    back = {c["id"]: c["kind"] for c in diff(client, b, a).json()["rules"]["changes"]}
    assert back[fourth] == "quitada" and back[first] == "empeoro"


def test_analisis_sin_reglas(client, settings, ids):
    from app.db import connect

    conn = connect(settings.database_path)
    try:
        for report_id in ids[:2]:
            conn.execute("DELETE FROM business_rule_checks WHERE report_id = ?", (report_id,))
        conn.commit()
    finally:
        conn.close()
    body = diff(client, ids[1], ids[0]).json()
    assert body["rules"] is None
    # Uno solo con reglas: se dice cuál no las revisó
    rules = diff(client, ids[1], ids[2]).json()["rules"]
    assert rules["a_checked"] is False and rules["b_checked"] is True


def test_cambios_de_la_app_de_cada_lado(client, ids):
    body = diff(client, ids[1], ids[0]).json()
    assert body["a_app_changes"] == [] and body["b_app_changes"] == []
