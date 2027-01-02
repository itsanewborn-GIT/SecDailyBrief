"""Les renvois entre documents doivent résoudre : fichier, ligne, ancre, titre cité.

La règle du dépôt est de mécaniser ce qui peut l'être. Les cinq documents ne fusionnent pas -
lecteurs et rôles différents - mais leurs renvois croisés ne corrigent la dérive que si quelque
chose les vérifie. Ce test le fait pour les formes réellement utilisées : liens Markdown,
références en code (`docs/RELEASE.md:132`), et titres de section cités entre guillemets.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOCUMENTS = [RACINE / "README.md", *sorted((RACINE / "docs").glob("*.md"))]
#: Documents cités par nom mais qui ne vivent pas ici : `SOURCES.md` dans le dépôt du moteur,
#: `AGENTS.md` à la racine du workspace (règle de travail, hors des deux dépôts).
# Documents qui vivent dans le dépôt du moteur, pas ici : EDITION.md y décrit le contrat de
# l'édition JSON que le lecteur consommera (moteur 638f0e6, 2 janvier 2027).
EXTERNES = {"SOURCES.md", "AGENTS.md", "EDITION.md"}

LIEN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_DOCS = re.compile(r"`(docs/[A-Za-z0-9_.-]+\.md)(?::(\d+))?`")
CODE_COURT = re.compile(r"`([A-Z][A-Za-z0-9_.-]*\.md)(?::(\d+))?`")
TITRE_CITE = re.compile(r"`docs/([A-Za-z0-9_.-]+\.md)`\s*\(\s*[\"“](.+?)[\"”]\s*\)")


def _slug(titre: str) -> str:
    """L'ancre GitHub d'un titre, pour les accents et la ponctuation des docs."""
    texte = titre.strip().lower()
    texte = re.sub(r"<[^>]+>", "", texte)
    texte = re.sub(r"[`*_~]", "", texte)
    texte = re.sub(r"[^\w\s-]", "", texte, flags=re.UNICODE)
    return re.sub(r"\s+", "-", texte.strip()).strip("-")


def _titres(fichier: Path) -> set[str]:
    resultat = set()
    dans_code = False
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
        if ligne.strip().startswith("```"):
            dans_code = not dans_code
            continue
        if dans_code:
            continue
        trouve = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", ligne)
        if trouve:
            resultat.add(_slug(trouve.group(2)))
    return resultat


def _sous_section(section: str, titre: str) -> str:
    """Le contenu d'un titre H3 jusqu'au prochain H3 ou H2."""
    debut = section.index(f"### {titre}\n") + len(f"### {titre}\n")
    fin = section.find("\n### ", debut)
    return section[debut:] if fin == -1 else section[debut:fin]


def _resoudre(fichier: Path, chemin: str) -> Path | None:
    """Le fichier visé, ou None si le renvoi sort du dépôt (page GitHub, URL)."""
    if not chemin:
        return fichier
    candidat = (fichier.parent / chemin).resolve()
    try:
        candidat.relative_to(RACINE)
    except ValueError:
        return None
    if not candidat.exists() and (RACINE / chemin).exists():
        return RACINE / chemin
    return candidat


def test_les_renvois_entre_documents_resolvent():
    problemes = []
    for fichier in DOCUMENTS:
        texte = fichier.read_text(encoding="utf-8")

        for cible in LIEN.findall(texte):
            cible = cible.strip().strip("<>")
            if cible.startswith(("http://", "https://", "mailto:", "#")):
                continue
            chemin, _, ancre = cible.partition("#")
            if not chemin.endswith(".md"):
                continue                    # page GitHub (../../releases/latest)
            destination = _resoudre(fichier, chemin)
            if destination is None or not destination.exists():
                problemes.append(f"{fichier.name}: lien mort vers {cible}")
                continue
            if ancre and ancre not in _titres(destination):
                problemes.append(f"{fichier.name}: ancre absente dans {cible}")

        for chemin, ligne in CODE_DOCS.findall(texte) + CODE_COURT.findall(texte):
            if chemin in EXTERNES:
                continue
            destination = _resoudre(fichier, chemin)
            if destination is None or not destination.exists():
                problemes.append(f"{fichier.name}: référence à un fichier absent : {chemin}")
                continue
            if ligne:
                total = len(destination.read_text(encoding="utf-8").splitlines())
                if not 1 <= int(ligne) <= total:
                    problemes.append(
                        f"{fichier.name}: {chemin}:{ligne} hors du fichier ({total} lignes)")

        for nom, titre in TITRE_CITE.findall(texte):
            destination = _resoudre(fichier, f"docs/{nom}")
            if destination is None or not destination.exists():
                problemes.append(f"{fichier.name}: section citée d'un fichier absent : {nom}")
            elif _slug(titre) not in _titres(destination):
                problemes.append(f"{fichier.name}: section absente de {nom} : {titre!r}")

    assert not problemes, "\n".join(problemes)


def test_launch_annonce_le_bon_nombre_de_sources():
    """m-4 et A15-L8 : le compte annonce suit les sources actives."""
    texte = (RACINE / "docs" / "launch.md").read_text(encoding="utf-8")
    assert not re.search(r"\b200\b.{0,40}\bsources?\b", texte, re.IGNORECASE)
    assert "208 sources" in texte
    assert not re.search(r"\b23\s+CERT\b", texte)


def test_le_readme_contient_le_guide_illustre_des_canaux():
    """Le « ? » ouvre le README : les captures, les étapes et les tests doivent y être."""
    texte = (RACINE / "README.md").read_text(encoding="utf-8")
    section = texte.split("## Connecting the alert channels", 1)[1].split("\n## ", 1)[0]
    titres = _titres(RACINE / "README.md")
    attendus = {
        "Discord": ("discord-webhook.png", ("Server Settings", "Manage Webhooks")),
        "Slack": ("slack-webhook.png", ("Incoming Webhooks", "Add New Webhook")),
        "Telegram": ("telegram-bot.png", ("@BotFather", "getUpdates")),
    }
    for nom, (image, etapes) in attendus.items():
        bloc = _sous_section(section, nom)
        assert nom.lower() in titres
        assert f"](docs/img/{image})" in bloc
        assert (RACINE / "docs" / "img" / image).is_file()
        for etape in etapes:
            assert etape in bloc
    assert "### Testing a channel" in section
    assert "testing-a-channel" in titres
    assert "if-a-credential-leaks" in titres
    assert '<a id="if-a-webhook-leaks"></a>' in texte
    assert "bluesky" in titres
    assert "Privacy & security" in _sous_section(section, "BlueSky")
    assert "App passwords" in _sous_section(section, "BlueSky")
    for bouton in ("Tester Slack", "Tester Discord", "Tester Telegram", "Tester Bluesky"):
        assert bouton in _sous_section(section, "Testing a channel")
    chemin_redirection = RACINE / "docs" / "ALERTES.md"
    redirection = chemin_redirection.read_text(encoding="utf-8")
    assert "../README.md#connecting-the-alert-channels" in redirection
    ancres = _titres(chemin_redirection)
    for ancre in ("bluesky", "discord", "slack", "telegram", "checking-that-it-works",
                  "if-a-webhook-leaks"):
        assert ancre in ancres


def test_le_readme_derive_ses_compteurs_du_moteur_epingle():
    """Un ajout de source ne doit pas laisser le README annoncer l'ancien catalogue."""
    from secdailybrief import engine

    veille = engine.module()
    rss = len(veille.RSS_SOURCES)
    actifs = sum(1 for source in veille.RSS_SOURCES if not source.get("disabled"))
    extra = veille.EXTRA_SOURCES
    total = rss + extra
    tentes = actifs + extra
    texte = (RACINE / "README.md").read_text(encoding="utf-8")

    assert f"**{total} sources catalogued, up to {tentes} attempted" in texte
    assert f"**{total} sources** catalogued ({rss} feeds and {extra} API collectors)" in texte
    assert f"**up to {tentes} attempted**" in texte
    assert "two feeds are voluntarily disabled" in texte


def test_le_lien_sources_suit_le_moteur_epingle():
    """Le SOURCES.md montré au lecteur est celui du commit réellement embarqué."""
    verrou = json.loads((RACINE / "vendor" / "engine.json").read_text(encoding="utf-8"))
    texte = (RACINE / "README.md").read_text(encoding="utf-8")
    assert f"Sec_Daily_report-/blob/{verrou['commit']}/SOURCES.md" in texte


def test_la_licence_apache_ses_notices_et_sa_presence_dans_les_archives():
    licence = (RACINE / "LICENSE").read_text(encoding="utf-8")
    notice = (RACINE / "NOTICE").read_text(encoding="utf-8")
    contribution = (RACINE / "CONTRIBUTING.md").read_text(encoding="utf-8")

    assert "Apache License" in licence and "Version 2.0, January 2004" in licence
    assert "SecDailyBrief" in notice and "github.com/itsanewborn-GIT/SecDailyBrief" in notice
    assert "Apache License 2.0" in contribution
    assert "Developer Certificate of Origin" in contribution
    pyproject = (RACINE / "pyproject.toml").read_text(encoding="utf-8")
    assert 'license = "Apache-2.0"' in pyproject
    assert 'license-files = ["LICENSE", "NOTICE"]' in pyproject
    for nom in ("README.txt", "README-linux.txt"):
        paquet = (RACINE / "build" / nom).read_text(encoding="utf-8")
        assert "Apache License 2.0: see LICENSE and NOTICE" in paquet
    assert 'Copy-Item "NOTICE"' in (
        RACINE / "build" / "build.ps1").read_text(encoding="utf-8")
    assert 'cp LICENSE NOTICE CHANGELOG.md' in (
        RACINE / "build" / "build.sh").read_text(encoding="utf-8")


def test_le_guide_developpement_installe_le_verrou_hache():
    """o-1 (audit du 20 décembre) : le guide ne doit pas installer sans empreintes."""
    texte = (RACINE / "README.md").read_text(encoding="utf-8")
    bloc = texte.split("## Development", 1)[1].split("```", 2)[1]

    assert "--require-hashes -r requirements-ci.lock" in bloc
    assert "-r requirements.txt" not in bloc


def test_chaque_dependance_de_requirements_est_hachee_dans_le_verrou():
    """o-1 : chaque épingle directe de requirements.txt figure dans le verrou haché."""
    verrou = (RACINE / "requirements-ci.lock").read_text(encoding="utf-8")
    directes = [ligne.strip() for ligne in
                (RACINE / "requirements.txt").read_text(encoding="utf-8").splitlines()
                if ligne.strip() and not ligne.lstrip().startswith("#")]
    assert directes
    for epingle in directes:
        nom, version = epingle.split("==", 1)
        motif = re.compile(
            rf"^{re.escape(nom)}=={re.escape(version)} \\\n(?:    --hash=sha256:[0-9a-f]+\n?)+",
            re.MULTILINE | re.IGNORECASE)
        assert motif.search(verrou), f"{epingle} n'a pas de bloc haché dans requirements-ci.lock"


def test_les_compteurs_de_tests_de_tests_md_suivent_le_changelog():
    """m-4 (audit du 20 décembre) : le compteur daté du CHANGELOG et TESTS.md concordent."""
    changelog = " ".join((RACINE / "CHANGELOG.md").read_text(encoding="utf-8").split())
    courant = changelog.split("## 1.0.2", 1)[1]
    chiffres = re.search(
        r"(\d+) app tests: (\d+) passed and (\d+) skipped on Windows; "
        r"(\d+) passed and (\d+) skipped under Linux", courant)
    assert chiffres, "la section 1.0.2 doit publier les compteurs de la suite"

    page = " ".join((RACINE / "docs" / "TESTS.md").read_text(encoding="utf-8").split())
    declares = re.search(
        r"\((\d+) tests: (\d+) passed and (\d+) skipped on Windows; "
        r"(\d+) passed and (\d+) skipped under Linux\)", page)
    assert declares, "docs/TESTS.md doit porter les memes compteurs"
    assert declares.groups() == chiffres.groups()
    assert int(declares.group(1)) == int(declares.group(2)) + int(declares.group(3))
    assert int(declares.group(1)) == int(declares.group(4)) + int(declares.group(5))


def test_le_changelog_courant_porte_unreleased_et_conserve_les_versions_publiees():
    courant = (RACINE / "CHANGELOG.md").read_text(encoding="utf-8")

    assert re.findall(r"^## (.+)$", courant, re.MULTILINE) == [
        "Unreleased", "1.0.2, 29 December 2026",
        "1.0.1, 25 December 2026", "1.0.0, 25 December 2026"]
