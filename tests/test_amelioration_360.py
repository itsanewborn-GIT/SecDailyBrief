"""Quick wins de la phase 1 : preuves sur le courriel, l'aperçu et l'archive livrés."""
from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from email import message_from_bytes, policy
from pathlib import Path

from secdailybrief import archive

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "vendor"))
import veille  # noqa: E402


def _rapports():
    article = veille.Article(
        source="Exemple",
        title="Faille de démonstration",
        link="https://example.test/alerte",
        date=datetime(2026, 12, 21, 8, tzinfo=timezone.utc),
        score=20,
        cves=("CVE-2026-61000",),
    )
    groupe = {veille.ALERTS: [article]}
    partage = {
        "date": "2026-12-21",
        "textes": {"x": {"texte": "x"}, "bluesky": {"texte": "b"}},
    }
    html = veille.render_html(groupe, [], max_articles=100, partage=partage)
    texte = veille.render_text(groupe, [], max_articles=100, partage=partage)
    return html, texte


def _seuls_logos_partage_distants(document: str) -> None:
    sources = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', document, re.IGNORECASE)
    assert sources == [
        f"{veille.PARTAGE_LOGO_BASE}{cle}.png"
        for cle in ("x", "bluesky", "telegram")]
    assert document.count("<img ") == 3
    assert "discord.png" not in document
    assert 'title="Partager sur Discord"' in document and ">Discord</a>" in document


def test_le_courriel_html_livre_ne_charge_que_les_logos_de_partage():
    html, texte = _rapports()

    message = message_from_bytes(
        veille.build_message("bot@example.test", "dest@example.test", "Rapport",
                             html, texte).as_bytes(),
        policy=policy.default,
    )
    corps_html = [p for p in message.walk() if p.get_content_type() == "text/html"]

    assert len(corps_html) == 1
    _seuls_logos_partage_distants(corps_html[0].get_content())


def test_l_apercu_et_chaque_page_d_archive_ne_chargent_que_les_logos_de_partage(tmp_path):
    html, texte = _rapports()
    apercu = tmp_path / "preview.html"
    apercu.write_text(html, encoding="utf-8")
    _seuls_logos_partage_distants(apercu.read_text(encoding="utf-8"))

    archive.enregistrer(tmp_path, "2026-12-21", html, texte)
    archive.reconstruire(tmp_path)
    pages = list((tmp_path / "archive").glob("*.html"))
    assert pages

    for page in pages:
        contenu = page.read_text(encoding="utf-8")
        if page.name == archive.NOM_ACCUEIL:
            assert "<img" not in contenu.lower()
        else:
            _seuls_logos_partage_distants(contenu)
