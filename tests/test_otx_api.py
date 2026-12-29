"""Clé API AlienVault OTX : champ unique validé, transmis par le tube de secrets."""
from __future__ import annotations

from secdailybrief import __main__ as point_entree
from secdailybrief import config, runner

# Fausse clé construite à l'exécution : aucun littéral de credential dans le fichier suivi.
CLE = "-".join(("fixture", "otx", "0123456789"))
ENV = "otx_api_key".upper()


def test_la_cle_otx_est_declaree_validee_et_transmise_par_le_tube():
    nom = "otx_api_key"
    assert nom in config.CLES_MOTEUR
    assert nom in config.FORMES_CLES
    assert config.cle_api_invalide(nom, "") is None
    assert config.cle_api_invalide(nom, CLE) is None
    assert config.cle_api_invalide(nom, "deux mots") == "cle"
    assert config.cle_api_invalide(nom, "a" * 7) == "cle"
    assert config.cle_api_invalide(nom, "a" * 257) == "cle"
    assert point_entree._CLES_SECRETES.count(ENV) == 1
    assert len(point_entree._CLES_SECRETES) == 8
    assert runner.secrets_enfant({}, "", {nom: CLE}) == {ENV: CLE}


def test_une_cle_otx_absente_ne_cree_pas_de_variable_env():
    assert runner.secrets_enfant({}, "", {"otx_api_key": ""}) == {}
