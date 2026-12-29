"""Cadence des alertes immédiates : réglage « heures_alerte », défaut 1 h, bornes 1..24."""

from __future__ import annotations

import pytest

from secdailybrief import config


def _valider(**champs):
    base = dict(config.DEFAUTS, email_user="bot@example.com")
    base.update(champs)
    return config.valider(base)


def test_le_defaut_et_les_valeurs_proposees_sont_une_heure():
    assert config.DEFAUTS["heures_alerte"] == 1
    assert _valider() == []
    for heures in (1, 2, 3, 4, 6, 8, 12, 24, "2"):
        assert "planif.heures_alerte" not in _valider(heures_alerte=heures)


@pytest.mark.parametrize("mauvais", [0, 25, -1, True, 1.5, "abc", None])
def test_une_cadence_hors_bornes_est_signalee(mauvais):
    assert "planif.heures_alerte" in _valider(heures_alerte=mauvais)


def test_les_neuf_langues_ont_le_libelle_et_l_aide():
    from secdailybrief import i18n

    for code in i18n.TEXTES:
        textes = i18n.textes(code)
        assert textes.get("planif.heures_alerte")
        assert textes.get("planif.heures_alerte.aide")
        assert "3 h" not in textes["planif.alertes"]
        assert "3 hour" not in textes["planif.alertes"]
