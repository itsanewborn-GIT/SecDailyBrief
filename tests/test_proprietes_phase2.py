"""Propriétés reproductibles ajoutées en phase 2 (aucune dépendance de fuzzing)."""
from __future__ import annotations

import json
import random

from secdailybrief import evenements, exposition, sbom


def _evenement_valide():
    return {
        "schema": "secdailybrief.run", "version": 1, "mode": "daily", "status": "sent",
        "exit_code": 0, "reason": None, "duration_ms": 10,
        "started_at": "2026-12-21T10:00:00+00:00",
        "finished_at": "2026-12-21T10:00:01+00:00", "edition_id": None,
        "sources": {"attempted": 1, "ok": 1, "error": 0, "cache": 0,
                    "not_configured": 0, "disabled": 0},
        "db": {"open": True, "schema_version": 2},
        "deliveries": [{"canal": "email", "objet": "message", "etat": "delivered"}],
    }


def test_propriete_l_adaptateur_d_evenement_refuse_sans_lever_les_formes_abimees():
    alea = random.Random(20261221)
    champs = ["version", "mode", "status", "exit_code", "duration_ms", "sources", "db",
              "deliveries", "started_at", "edition_id"]
    valeurs = [None, True, -1, 2, "inconnu", [], {}, "x" * 300]
    for _ in range(80):
        donnees = _evenement_valide()
        champ = alea.choice(champs)
        if champ == "sources":
            donnees["sources"][alea.choice(list(donnees["sources"]))] = alea.choice(valeurs)
        elif champ == "db":
            donnees["db"][alea.choice(["open", "schema_version"])] = alea.choice(valeurs)
        elif champ == "deliveries":
            donnees["deliveries"] = alea.choice(valeurs)
        else:
            donnees[champ] = alea.choice(valeurs)
        resultat = evenements.depuis_dict(donnees)
        assert resultat is None or isinstance(resultat, evenements.EvenementRun)


def test_propriete_cpe_et_champs_invalides_sont_refuses_de_facon_stable():
    alea = random.Random(360)
    for _ in range(100):
        champs_cpe = [alea.choice(["a", "o", "h"])] + [
            "".join(alea.choice("abcdef0123456789._-") for _ in range(alea.randrange(1, 8)))
            for _ in range(10)]
        cpe = "cpe:" + ".".join(("2", "3")) + ":" + ":".join(champs_cpe)
        actif = {"nom": "Actif", "editeur": "Editeur", "produit": "Produit",
                 "version": "1.2.3", "cpe": cpe}
        assert exposition.valider_actif(actif) == []
        actif["cpe"] = cpe + ":en-trop"
        assert any(p.startswith("cpe :") for p in exposition.valider_actif(actif))
        champ = alea.choice(["editeur", "produit", "version"])
        actif = {"nom": "Actif", "editeur": "Editeur", "produit": "Produit",
                 "version": "1.2.3"}
        actif[champ] += alea.choice(":*?\r\n\x00")
        assert any(champ in p for p in exposition.valider_actif(actif))


def test_propriete_l_apercu_sbom_range_chaque_composant_dans_un_seul_etat(tmp_path):
    alea = random.Random(12122026)

    def composant(rang):
        valeur = {"name": f"produit{rang}" if alea.random() < 0.8 else "",
                  "version": "1.0" if alea.random() < 0.8 else "",
                  "publisher": "Editeur" if alea.random() < 0.8 else ""}
        if alea.random() < 0.3:
            valeur["components"] = [composant(rang + 100)]
        return valeur

    for essai in range(15):
        composants = [composant(rang) for rang in range(alea.randrange(1, 6))]
        chemin = tmp_path / f"sbom-{essai}.json"
        chemin.write_text(json.dumps({
            "bomFormat": "CycloneDX", "specVersion": "1.5", "components": composants,
        }), encoding="utf-8")
        apercu = sbom.preparer_import(chemin, [])
        assert apercu.total_lus == (
            len(apercu.candidats) + len(apercu.doublons) + len(apercu.rejetes))
        assert all(set(a) == {"nom", "editeur", "produit", "version", "cpe"}
                   for a in apercu.candidats)
