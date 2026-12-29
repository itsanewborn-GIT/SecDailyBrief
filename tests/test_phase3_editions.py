"""Phase 3 : profils d'édition persistables et planifiés, sans fenêtre Tk."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from secdailybrief import editions, runner, schedule
from secdailybrief.assistant import AssistantMixin


class _Assistant(AssistantMixin):
    def __init__(self, dossier):
        self.dossier = dossier
        self.reglages = {}
        self.statuts = []

    def _texte(self, cle):
        return cle

    def _afficher_statut(self, texte):
        self.statuts.append(texte)


def _profil_complet():
    return {
        "titre": "Direction",
        "destinataire": "dest@example.test",
        "fenetre_heures": 12,
        "format": ["html", "pdf"],
        "perimetre": {"targets": ["Serveur interne"]},
        "planification": {"heure": "07:30"},
    }


def test_enregistrer_et_recharger_un_profil_avec_planification(tmp_path):
    profils = {"direction": _profil_complet()}
    editions.enregistrer(tmp_path, profils)

    relus = editions.charger(tmp_path)
    assert relus == profils
    execution = editions.preparer(tmp_path, {"recipient_email": "base@example.test"},
                                  "direction")
    assert execution.reglages["recipient_email"] == "dest@example.test"
    assert execution.reglages["window_hours"] == 12
    assert "planification" not in execution.reglages
    assert execution.dossier_etat == editions.dossier_etats(tmp_path) / "direction"
    assert execution.identifiant == "direction"
    assert json.loads(editions.chemin(tmp_path).read_text(encoding="utf-8")) == profils


@pytest.mark.parametrize("planification", [
    {}, {"heure": "25:00"}, {"heure": "7:30"}, {"heure": 730},
    {"heure": "07:30", "minute": 1}, "07:30", None,
])
def test_une_planification_invalide_est_refusee_sans_ecrire(tmp_path, planification):
    with pytest.raises(editions.ErreurEdition, match="planification"):
        editions.enregistrer(tmp_path, {"direction": {"planification": planification}})

    assert not editions.chemin(tmp_path).exists()


def test_la_planification_seule_est_refusee(tmp_path):
    with pytest.raises(editions.ErreurEdition, match="planification seule"):
        editions.enregistrer(tmp_path, {"direction": {"planification": {"heure": "07:30"}}})
    assert not editions.chemin(tmp_path).exists()


def test_une_ecriture_invalide_ne_remplace_pas_le_fichier_valide(tmp_path):
    editions.enregistrer(tmp_path, {"direction": _profil_complet()})
    avant = editions.chemin(tmp_path).read_bytes()

    with pytest.raises(editions.ErreurEdition):
        editions.enregistrer(tmp_path, {"direction": {"fenetre_heures": 0}})

    assert editions.chemin(tmp_path).read_bytes() == avant


def test_le_nom_de_tache_est_prefixe_et_controle():
    assert editions.nom_tache("direction") == "SecDailyBrief-Edition-direction"
    assert len(editions.nom_tache("a" * 32)) <= 64
    with pytest.raises(editions.ErreurEdition):
        editions.nom_tache("../évasion")
    with pytest.raises(editions.ErreurEdition):
        editions.nom_tache("Majuscule")


def test_programmer_editions_installe_et_retire_seulement_les_taches_concernees(
        tmp_path, monkeypatch):
    editions.enregistrer(tmp_path, {
        "direction": {"destinataire": "dest@example.test",
                      "planification": {"heure": "07:30"}},
        "sans_tache": {"destinataire": "autre@example.test"},
    })
    faux = _Assistant(tmp_path)
    installes = {}
    supprimees = []
    reelles = {"SecDailyBrief-Edition-sans_tache", "SecDailyBrief-Edition-orpheline"}
    monkeypatch.setattr(runner, "commande_tache",
                        lambda mode="run": ["pythonw.exe", "--run"])
    monkeypatch.setattr(schedule, "installer",
                        lambda xml, nom=schedule.NOM_TACHE: (
                            installes.setdefault(nom, []).append(xml), reelles.add(nom)))
    monkeypatch.setattr(schedule, "supprimer",
                        lambda nom=schedule.NOM_TACHE: (
                            supprimees.append(nom), reelles.discard(nom)))
    monkeypatch.setattr(schedule, "lister", lambda prefixe: sorted(reelles))

    faux._programmer_editions()

    assert list(installes) == ["SecDailyBrief-Edition-direction"]
    xml = installes["SecDailyBrief-Edition-direction"][-1]
    assert "<Arguments>--run --edition direction --planifie</Arguments>" in xml
    assert "T07:30:00" in xml
    assert supprimees == ["SecDailyBrief-Edition-orpheline",
                          "SecDailyBrief-Edition-sans_tache"]

    editions.enregistrer(tmp_path, {
        "direction": {"destinataire": "dest@example.test"},
        "sans_tache": {"destinataire": "autre@example.test"},
    })
    faux._programmer_editions()
    assert "SecDailyBrief-Edition-direction" in supprimees


def test_une_enumeration_en_echec_garde_le_retrait_direct_du_profil_connu(
        tmp_path, monkeypatch):
    editions.enregistrer(tmp_path, {"direction": {"destinataire": "dest@example.test"}})
    faux = _Assistant(tmp_path)
    supprimees = []
    monkeypatch.setattr(schedule, "lister",
                        lambda prefixe: (_ for _ in ()).throw(OSError("planificateur muet")))
    monkeypatch.setattr(schedule, "existe", lambda nom=schedule.NOM_TACHE: True)
    monkeypatch.setattr(schedule, "supprimer",
                        lambda nom=schedule.NOM_TACHE: supprimees.append(nom))

    faux._programmer_editions()

    assert supprimees == ["SecDailyBrief-Edition-direction"]
    assert faux.statuts, "l'échec du listage doit être signalé"


def test_migrer_taches_verifie_aussi_les_editions_planifiees(tmp_path, monkeypatch):
    editions.enregistrer(tmp_path, {"direction": {
        "destinataire": "dest@example.test", "planification": {"heure": "07:30"}}})
    ancien = tmp_path / "ancien" / "SecDailyBrief.exe"
    ancien.parent.mkdir()
    ancien.write_bytes(b"MZ")
    faux = _Assistant(tmp_path)
    monkeypatch.setattr(schedule, "commande_installee",
                        lambda nom=schedule.NOM_TACHE: (
                            (str(ancien), "--old")
                            if nom == "SecDailyBrief-Edition-direction" else None))
    monkeypatch.setattr(schedule, "meme_commande", lambda installee, attendue: False)
    monkeypatch.setattr(schedule, "lister",
                        lambda prefixe: ["SecDailyBrief-Edition-direction"])
    appels = []
    monkeypatch.setattr(faux, "_programmer", lambda *a, **k: appels.append(1))

    pending = faux._migrer_taches()

    assert [tache["nom"] for tache in pending] == ["SecDailyBrief-Edition-direction"]
    assert appels == []


def test_migrer_taches_migre_une_edition_dont_l_executable_a_disparu(tmp_path, monkeypatch):
    editions.enregistrer(tmp_path, {"direction": {
        "destinataire": "dest@example.test", "planification": {"heure": "07:30"}}})
    faux = _Assistant(tmp_path)
    manquant = tmp_path / "disparu" / "SecDailyBrief.exe"
    monkeypatch.setattr(schedule, "commande_installee",
                        lambda nom=schedule.NOM_TACHE: (
                            (str(manquant), "--old")
                            if nom == "SecDailyBrief-Edition-direction" else None))
    monkeypatch.setattr(schedule, "meme_commande", lambda installee, attendue: False)
    monkeypatch.setattr(schedule, "lister",
                        lambda prefixe: ["SecDailyBrief-Edition-direction"])
    migrations = []
    monkeypatch.setattr(schedule, "remplacer_commande",
                        lambda nom, executable, arguments: migrations.append(
                            (nom, str(executable), arguments)))
    monkeypatch.setattr(faux, "_programmer", lambda *a, **k: pytest.fail("_programmer interdit"))

    pending = faux._migrer_taches()

    commande = runner.commande_tache("run")
    assert pending == []
    assert migrations == [("SecDailyBrief-Edition-direction", str(Path(commande[0])),
                           " ".join(commande[1:] + ["--edition", "direction", "--planifie"]))]
