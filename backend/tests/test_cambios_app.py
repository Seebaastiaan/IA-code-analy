"""Cambios guardados en la app: un análisis nuevo vuelve a clonar y los aplica otra vez (app.editor.cambios)."""

import subprocess

from app.analyses.workspace import Workspace
from app.analysis import clone as clone_mod
from tests.test_analysis import URL, wait_done

ORIGINAL = "print('hola')\n"
SAVED = "print('adios')\n"


def analyze(client, **body) -> dict:
    job = wait_done(client, client.post("/api/analyze", json={"url": URL, **body}).json()["job_id"])
    assert job["status"] == "done", job
    return job


def save(client, repo_id, content, path="main.py", **extra):
    res = client.put("/api/file", json={"repo_id": repo_id, "path": path, "content": content, **extra})
    assert res.status_code == 200, res.text
    return res.json()


def changes(client, repo_id) -> dict:
    return client.get(f"/api/repos/{repo_id}/changes").json()


def github_has(cloner, content: str, path: str = "main.py") -> None:
    """El siguiente clonado trae `path` con otro contenido (alguien lo cambió en GitHub)."""
    original = cloner.clone

    def clone(settings, repo_id, url, branch, token, attempt):
        result = original(settings, repo_id, url, branch, token, attempt)
        (clone_mod.clones_root(settings) / f"{repo_id}.tmp-{attempt}" / path).write_text(content, encoding="utf-8")
        return result

    cloner.clone = clone


def test_lo_guardado_se_vuelve_a_aplicar_al_analizar(client, settings):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED)
    [change] = changes(client, repo_id)["changes"]
    assert change["path"] == "main.py" and change["status"] == "pendiente" and change["branch"] == "main"
    assert (change["added"], change["removed"]) == (1, 1)

    job = analyze(client)
    # El clon nuevo trae la versión de GitHub, pero se analiza la guardada
    assert Workspace(settings, repo_id).read("main.py") == SAVED
    assert any("1 archivo(s) guardado(s) en la app se aplican" in line for line in job["logs"])
    assert client.get(f"/api/report/{job['report_id']}").json()["app_changes"] == ["main.py"]
    # Se sigue recordando hasta que llegue a GitHub
    assert changes(client, repo_id)["changes"][0]["status"] == "aplicado"
    job = analyze(client)
    assert Workspace(settings, repo_id).read("main.py") == SAVED


def test_volver_al_original_deja_de_seguir_el_cambio(client):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED)
    save(client, repo_id, ORIGINAL)
    assert changes(client, repo_id)["changes"] == []


def test_si_ya_se_subio_a_github_se_olvida(client, settings, cloner):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED)
    github_has(cloner, SAVED)
    job = analyze(client)
    assert changes(client, repo_id)["changes"] == []
    assert client.get(f"/api/report/{job['report_id']}").json()["app_changes"] == []
    assert any("ya está(n) en GitHub" in line for line in job["logs"])


def test_si_cambio_en_github_no_se_pisa(client, settings, cloner):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED)
    github_has(cloner, "print('otra persona')\n")
    job = analyze(client)
    # Se analiza lo de GitHub y el cambio queda en conflicto para que la persona decida
    assert Workspace(settings, repo_id).read("main.py") == "print('otra persona')\n"
    assert changes(client, repo_id)["changes"][0]["status"] == "conflicto"
    assert any("cambió en GitHub y también en la app" in line for line in job["logs"])
    # Guardar de nuevo sobre la versión de GitHub: esa pasa a ser la original
    save(client, repo_id, "print('las dos')\n")
    [change] = changes(client, repo_id)["changes"]
    assert change["status"] == "pendiente"
    analyze(client)
    assert Workspace(settings, repo_id).read("main.py") == "print('las dos')\n"


def test_otra_rama_no_recibe_el_cambio(client, settings):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED)
    analyze(client, branch="develop")
    assert Workspace(settings, repo_id).read("main.py") == ORIGINAL
    assert changes(client, repo_id)["changes"][0]["status"] == "otra_rama"
    # De vuelta en su rama se aplica
    analyze(client, branch="main")
    assert Workspace(settings, repo_id).read("main.py") == SAVED


def test_descartar_regresa_al_original(client, settings):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED, rule_ids=["RN-001"])
    res = client.delete(f"/api/repos/{repo_id}/changes", params={"path": "main.py"})
    assert res.status_code == 200, res.text
    assert res.json() == {"changes": [], "rule_fixes": []}
    assert Workspace(settings, repo_id).read("main.py") == ORIGINAL
    assert client.delete(f"/api/repos/{repo_id}/changes", params={"path": "main.py"}).status_code == 404


def test_reglas_corregidas_hasta_el_siguiente_analisis(client):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, SAVED, rule_ids=["RN-001", "RN-001"])
    [fix] = changes(client, repo_id)["rule_fixes"]
    assert fix["rule_id"] == "RN-001" and fix["files"] == ["main.py"]
    analyze(client)
    # El análisis ya las comprobó con el código corregido
    assert changes(client, repo_id)["rule_fixes"] == []


def test_parche_se_aplica_con_git(client, tmp_path):
    repo_id = analyze(client)["repo_id"]
    save(client, repo_id, "print('adios')")  # sin salto de línea final
    save(client, repo_id, "def suma(a, b):\n    return a + b + 0\n", path="app/core/servicio.py")
    res = client.get(f"/api/repos/{repo_id}/changes/patch")
    assert res.status_code == 200
    assert "api-pagos-cambios.patch" in res.headers["content-disposition"]
    repo = tmp_path / "repo"
    (repo / "app" / "core").mkdir(parents=True)
    (repo / "main.py").write_text(ORIGINAL, encoding="utf-8")
    (repo / "app" / "core" / "servicio.py").write_text("def suma(a, b):\n    return a + b\n", encoding="utf-8")
    (tmp_path / "cambios.patch").write_bytes(res.content)
    subprocess.run(["git", "apply", str(tmp_path / "cambios.patch")], cwd=repo, check=True, capture_output=True)
    assert (repo / "main.py").read_text(encoding="utf-8") == "print('adios')"
    assert (repo / "app" / "core" / "servicio.py").read_text(encoding="utf-8") == "def suma(a, b):\n    return a + b + 0\n"


def test_sin_cambios_no_hay_parche_y_otros_no_ven_los_cambios(client, anon):
    repo_id = analyze(client)["repo_id"]
    assert client.get(f"/api/repos/{repo_id}/changes/patch").status_code == 404
    assert anon.get(f"/api/repos/{repo_id}/changes", headers={"Authorization": ""}).status_code in (401, 404)
