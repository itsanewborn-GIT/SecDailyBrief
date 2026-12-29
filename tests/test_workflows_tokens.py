"""Les workflows emploient le jeton automatique github.token, pas secrets.GITHUB_TOKEN."""
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def test_les_workflows_emploient_github_token():
    workflows = sorted((RACINE / ".github" / "workflows").glob("*.yml"))
    assert workflows
    for chemin in workflows:
        texte = chemin.read_text(encoding="utf-8")
        assert "secrets.GITHUB_TOKEN" not in texte, chemin.name
    for nom in ("tests.yml", "release.yml"):
        assert "github.token" in (RACINE / ".github" / "workflows" / nom).read_text(
            encoding="utf-8"), nom
