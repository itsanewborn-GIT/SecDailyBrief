"""Sondes de l'audit sécurité du 20 décembre 2026 (application)."""
from __future__ import annotations

import re
from pathlib import Path

from secdailybrief import config, runner

RACINE = Path(__file__).resolve().parents[1]


def test_le_build_local_verifie_l_origine_du_moteur_sur_github():
    """M-1 : un build local ne doit pas se contenter de l'empreinte locale."""
    for nom in ("build.ps1", "build.sh"):
        texte = (RACINE / "build" / nom).read_text(encoding="utf-8")
        assert re.search(r"fetch_engine\.py\s+--verify\s+--reseau\b", texte), nom


def test_toute_cle_moteur_declaree_est_masquee_dans_le_journal(monkeypatch):
    """M-4 : le masquage suit CLES_MOTEUR, sans seconde liste a maintenir."""
    monkeypatch.setattr(config, "CLES_MOTEUR",
                        (*config.CLES_MOTEUR, "prochaine_cle_api"))
    valeur = "SENTINELLE-CLE-FUTURE-0123456789"

    secrets = runner._secrets_a_masquer({"prochaine_cle_api": valeur}, "", None)

    assert valeur in secrets
    assert valeur not in runner._masquer(f"erreur du moteur : {valeur}", secrets)
