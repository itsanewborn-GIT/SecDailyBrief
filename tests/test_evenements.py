"""Adaptateur typé de l'événement final de run."""
from __future__ import annotations

import json
import contextlib
import sys

from secdailybrief import archive, editions, evenements, historique, logging_setup, runner


def _brut(**modifications):
    donnees = {
        "schema": "secdailybrief.run",
        "version": 1,
        "mode": "daily",
        "status": "sent",
        "exit_code": 0,
        "reason": None,
        "duration_ms": 1234,
        "started_at": "2026-12-21T10:00:00+00:00",
        "finished_at": "2026-12-21T10:00:01+00:00",
        "edition_id": "direction",
        "sources": {
            "attempted": 197, "ok": 195, "error": 1, "cache": 1,
            "not_configured": 2, "disabled": 1,
        },
        "db": {"open": True, "schema_version": 2},
        "deliveries": [
            {"canal": "email", "objet": "message", "etat": "delivered"},
            {"canal": "pdf", "objet": "attachment", "etat": "failed"},
        ],
    }
    donnees.update(modifications)
    return donnees


def test_un_evenement_valide_est_lu_en_objets_types():
    evenement = evenements.depuis_dict(_brut())

    assert evenement is not None
    assert evenement.status == "sent" and evenement.mode == "daily"
    assert evenement.edition_id == "direction"
    assert evenement.sources["attempted"] == 197
    assert evenement.db_ouvert is True and evenement.db_schema_version == 2
    assert [livraison.etat for livraison in evenement.deliveries] == ["delivered", "failed"]


def test_une_autre_version_ou_un_statut_inconnu_sont_refuses():
    assert evenements.depuis_dict(_brut(version=2)) is None
    assert evenements.depuis_dict(_brut(version=True)) is None
    assert evenements.depuis_dict(_brut(status="peut-etre")) is None
    assert evenements.depuis_dict(_brut(mode="inconnu")) is None


def test_un_compteur_negatif_ou_un_bool_ne_passent_pas_pour_un_entier():
    donnees = _brut()
    donnees["sources"]["attempted"] = True
    assert evenements.depuis_dict(donnees) is None
    donnees = _brut()
    donnees["sources"]["error"] = -1
    assert evenements.depuis_dict(donnees) is None
    assert evenements.depuis_dict(_brut(deliveries=[{"canal": "email", "etat": "delivered"}])) is None


def test_un_fichier_absent_ou_abime_rend_none_sans_lever(tmp_path):
    assert evenements.lire(tmp_path / "absent.json") is None
    abime = tmp_path / "abime.json"
    abime.write_text("{", encoding="utf-8")
    assert evenements.lire(abime) is None
    trop_gros = tmp_path / "gros.json"
    trop_gros.write_text(json.dumps(_brut()) + " " * 300_000, encoding="utf-8")
    assert evenements.lire(trop_gros) is None


def test_le_fichier_valide_traverse_le_lecteur(tmp_path):
    chemin = tmp_path / "dernier_run.json"
    chemin.write_text(json.dumps(_brut()), encoding="utf-8")

    assert evenements.lire(chemin).status == "sent"


def test_un_json_trop_profond_rend_none_sans_faire_tomber_le_lanceur(tmp_path):
    chemin = tmp_path / "profond.json"
    chemin.write_text("[" * 5000 + "]" * 5000, encoding="utf-8")

    assert evenements.lire(chemin) is None


def test_le_lanceur_expose_edition_et_fichier_evenement(tmp_path):
    env = runner.environnement(
        {"email_user": "bot@example.test", "recipient_email": "dest@example.test"},
        "motdepasse", tmp_path, edition_id="direction",
        run_event_file=tmp_path / "dernier_run.json",
    )

    assert env["EDITION_ID"] == "direction"
    assert env["RUN_EVENT_FILE"] == str(tmp_path / "dernier_run.json")
    execution = editions.preparer(tmp_path, {"email_user": "bot@example.test"}, None)
    assert execution.identifiant == ""


def test_le_lanceur_consomme_l_evenement_et_l_historise_sans_secret(tmp_path, monkeypatch):
    @contextlib.contextmanager
    def libre(nom=None):
        yield True

    monkeypatch.setattr(runner.lock, "instance_unique", libre)
    event = _brut()
    script = tmp_path / "moteur.py"
    script.write_text(
        "import json, os\n"
        f"event = {event!r}\n"
        "open(os.environ['RUN_EVENT_FILE'], 'w', encoding='utf-8').write("
        "json.dumps(event))\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(runner, "commande_moteur",
                        lambda mode="run": [sys.executable, str(script)])
    journal = logging_setup.journaliser(tmp_path / "journal.log")
    config = {"email_user": "bot@example.test", "recipient_email": "dest@example.test",
              "timezone": "Europe/Brussels"}

    resultat = runner.executer(config, "motdepasse", journal, dossier=tmp_path,
                               preflight=False)

    assert resultat.statut == "ok" and resultat.evenement is not None
    assert resultat.evenement.status == "sent"
    entree = historique.charger()[-1]
    assert entree["statut"] == "sent"
    assert entree["livraisons"] == [
        {"canal": "email", "objet": "message", "etat": "delivered"},
        {"canal": "pdf", "objet": "attachment", "etat": "failed"},
    ]
    contenu = (tmp_path / "journal.log").read_text(encoding="utf-8")
    assert "Evenement de run : contrat v1, etat=sent" in contenu
    assert "http" not in json.dumps(entree).lower()


def test_un_evenement_invalide_ne_fabrique_pas_de_statut_detaille(tmp_path, monkeypatch):
    @contextlib.contextmanager
    def libre(nom=None):
        yield True

    monkeypatch.setattr(runner.lock, "instance_unique", libre)
    script = tmp_path / "moteur_brut.py"
    script.write_text(
        "import os\nopen(os.environ['RUN_EVENT_FILE'], 'w').write('{}')\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(runner, "commande_moteur",
                        lambda mode="run": [sys.executable, str(script)])
    journal = logging_setup.journaliser(tmp_path / "journal.log")

    resultat = runner.executer(
        {"email_user": "bot@example.test", "recipient_email": "dest@example.test",
         "timezone": "Europe/Brussels"},
        "motdepasse", journal, dossier=tmp_path, preflight=False,
    )

    assert resultat.statut == "ok" and resultat.evenement is None
    assert historique.charger()[-1]["statut"] == "ok"


def test_un_rapport_degrade_mais_envoye_est_quand_meme_archive(tmp_path, monkeypatch):
    @contextlib.contextmanager
    def libre(nom=None):
        yield True

    monkeypatch.setattr(runner.lock, "instance_unique", libre)
    event = _brut(status="degraded", reason="attachment_missing")
    script = tmp_path / "moteur_degrade.py"
    script.write_text(
        "import json, os\n"
        "from pathlib import Path\n"
        f"event = {event!r}\n"
        "Path('derniere_veille.json').write_text(json.dumps({'date': '2026-12-21'}),"
        " encoding='utf-8')\n"
        "Path('rapport.html').write_text('<h1>rapport envoye</h1>', encoding='utf-8')\n"
        "Path('rapport.txt').write_text('rapport envoye', encoding='utf-8')\n"
        "open(os.environ['RUN_EVENT_FILE'], 'w', encoding='utf-8').write("
        "json.dumps(event))\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(runner, "commande_moteur",
                        lambda mode="run": [sys.executable, str(script)])
    journal = logging_setup.journaliser(tmp_path / "journal.log")

    resultat = runner.executer(
        {"email_user": "bot@example.test", "recipient_email": "dest@example.test",
         "timezone": "Europe/Brussels"},
        "motdepasse", journal, dossier=tmp_path, preflight=False,
    )

    assert resultat.statut == "ok" and resultat.evenement is not None
    assert resultat.evenement.status == "degraded"
    assert archive.lire_index(tmp_path)
