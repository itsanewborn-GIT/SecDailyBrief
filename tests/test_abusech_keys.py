"""Une seule Auth-Key abuse.ch : validation, transmission, migration des anciens noms."""
from __future__ import annotations

import json

from secdailybrief import __main__ as point_entree
from secdailybrief import config, runner, secrets

# Valeurs factices construites à l'exécution : aucune chaîne ressemblant à une clé
# réelle dans le fichier suivi (gitleaks generic-api-key).
CLE = "-".join(("fixture", "abusech", "0123456789"))
CLE_PREMIERE = CLE + "-premiere"
CLE_SECONDE = CLE + "-seconde"
CLE_NOUVELLE = CLE + "-nouvelle"
ENV = "abusech_auth_key".upper()


def test_une_seule_cle_abusech_est_declaree_validee_et_transmise():
    nom = "abusech_auth_key"
    assert tuple(n for n in config.CLES_MOTEUR if n.startswith("abusech_")) == (nom,)
    assert nom in config.FORMES_CLES
    assert config.cle_api_invalide(nom, "") is None
    assert config.cle_api_invalide(nom, "AbCd_1234.eF-g") is None
    assert config.cle_api_invalide(nom, "deux mots") == "cle"
    assert config.cle_api_invalide(nom, "Auth-Key: AbCd_1234") == "cle"
    assert config.cle_api_invalide(nom, "a" * 7) == "cle"
    assert config.cle_api_invalide(nom, "a" * 257) == "cle"
    assert point_entree._CLES_SECRETES.count(ENV) == 1
    prefixe = ENV.split("_")[0]
    assert [cle for cle in point_entree._CLES_SECRETES if cle.startswith(prefixe)] == [ENV]
    jetons = {nom: CLE}
    envoyes = runner.secrets_enfant({}, "", jetons)
    assert envoyes == {ENV: CLE}


def test_une_cle_abusech_absente_ne_cree_pas_de_variable_env():
    assert runner.secrets_enfant({}, "", {"abusech_auth_key": ""}) == {}


def test_unifier_cles_abusech_migre_les_quatre_anciens_noms():
    anciens = (
        "abusech_malwarebazaar_auth_key", "abusech_threatfox_auth_key",
        "abusech_urlhaus_auth_key", "abusech_yaraify_auth_key",
    )
    commune = CLE
    jetons = {"smtp_password": "motdepasse", **{nom: commune for nom in anciens}}
    normalises, conflit = secrets.unifier_cles_abusech(jetons)
    assert not conflit
    assert normalises == {"smtp_password": "motdepasse", "abusech_auth_key": commune}
    assert not any(nom in normalises for nom in anciens)
    # Une valeur déjà commune n'est jamais écrasée par les anciennes.
    deja = {"abusech_auth_key": CLE_NOUVELLE, anciens[1]: commune}
    normalises2, conflit2 = secrets.unifier_cles_abusech(deja)
    assert not conflit2
    assert normalises2 == {"abusech_auth_key": CLE_NOUVELLE}
    # Anciennes divergentes : MalwareBazaar gagne et le conflit est signalé, sans valeur.
    divergents = {anciens[0]: CLE_PREMIERE, anciens[1]: CLE_SECONDE}
    normalises3, conflit3 = secrets.unifier_cles_abusech(divergents)
    assert conflit3 is True
    assert normalises3 == {"abusech_auth_key": CLE_PREMIERE}


def test_charger_jetons_normalise_et_persiste_la_migration(tmp_path, monkeypatch):
    anciens = {
        "smtp_password": "motdepasse-test",
        "abusech_malwarebazaar_auth_key": CLE,
        "abusech_threatfox_auth_key": CLE,
        "abusech_urlhaus_auth_key": CLE,
        "abusech_yaraify_auth_key": CLE,
    }
    monkeypatch.setattr(secrets, "charger", lambda _chemin: json.dumps(anciens))
    ecrits = []
    monkeypatch.setattr(secrets, "enregistrer_jetons",
                        lambda _chemin, jetons: ecrits.append(dict(jetons)))
    chemin = tmp_path / "secret.dpapi"
    resultat = secrets.charger_jetons(chemin, migrer=True)
    attendu = {"smtp_password": "motdepasse-test", "abusech_auth_key": CLE}
    assert resultat == attendu
    assert ecrits == [attendu]
    # Lecture seule : le résultat est normalisé en mémoire mais rien n'est réécrit.
    resultat2 = secrets.charger_jetons(chemin)
    assert resultat2 == attendu
    assert len(ecrits) == 1
