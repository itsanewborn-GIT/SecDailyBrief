"""Options de la source VulDB optionnelle : valeurs par défaut, aller-retour et flags moteur."""
from __future__ import annotations

from secdailybrief import config, runner


def test_vuldb_desactive_par_defaut_avec_filtre_stack_actif():
    assert config.DEFAUTS["vuldb_rss"] is False
    assert config.DEFAUTS["vuldb_stack_only"] is True
    assert "vuldb_rss" in {champ.cle for champ in config.CHAMPS}
    assert "vuldb_stack_only" in {champ.cle for champ in config.CHAMPS}


def test_vuldb_options_font_un_aller_retour_dans_config_json(tmp_path):
    reglages = dict(config.DEFAUTS, email_user="bot@example.org",
                    recipient_email="dest@example.org", vuldb_rss=True,
                    vuldb_stack_only=False)
    config.enregistrer(tmp_path, reglages)

    relus = config.charger(tmp_path)

    assert relus["vuldb_rss"] is True and relus["vuldb_stack_only"] is False
    assert config.valider(relus, exiger_envoi=False) == []


def test_le_lanceur_transmet_les_options_vuldb_au_moteur(tmp_path):
    base = {"email_user": "bot@example.org", "recipient_email": "dest@example.org",
            "timezone": "Europe/Brussels"}

    defauts = runner.environnement(base, "x", tmp_path)
    assert defauts["VULDB_RSS_ENABLED"] == "0"
    assert defauts["VULDB_STACK_ONLY"] == "1"
    actifs = runner.environnement(
        {**base, "vuldb_rss": True, "vuldb_stack_only": False}, "x", tmp_path)
    assert actifs["VULDB_RSS_ENABLED"] == "1"
    assert actifs["VULDB_STACK_ONLY"] == "0"


def test_le_mode_dedie_vuldb_existe_sans_exiger_de_mot_de_passe():
    assert runner.MODES["vuldb"] == ["--vuldb"]
    assert runner.commande_moteur("vuldb")[-1] == "--vuldb"
    assert runner.exige_mot_de_passe("vuldb") is False
