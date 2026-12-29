"""Import local d'un SBOM CycloneDX : lecture, rejets et confirmation."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from secdailybrief import exposition, sbom
from secdailybrief import __version__ as version_app


def _ecrire(tmp_path, donnees) -> object:
    chemin = tmp_path / "sbom.json"
    chemin.write_text(json.dumps(donnees), encoding="utf-8")
    return chemin


def _sbom(composants, **autres):
    return {"bomFormat": "CycloneDX", "specVersion": "1.5",
            "components": composants, **autres}


def test_un_composant_complet_devient_un_actif_sans_inventer_de_valeur(tmp_path):
    chemin = _ecrire(tmp_path, _sbom([{
        "type": "library", "name": "tomcat", "version": "9.0.85",
        "supplier": {"name": "Apache"}, "publisher": "ignored-publisher",
        "group": "ignored-group",
        "cpe": "cpe:2.3:a:apache:tomcat:9.0.85:*:*:*:*:*:*:*",
        "purl": "pkg:maven/org.apache.tomcat/tomcat@9.0.85",
    }]))

    apercu = sbom.preparer_import(chemin, [])

    assert apercu.total_lus == 1 and apercu.nb_nouveaux == 1
    assert apercu.candidats == [{
        "nom": "Apache tomcat", "editeur": "Apache", "produit": "tomcat",
        "version": "9.0.85",
        "cpe": "cpe:2.3:a:apache:tomcat:9.0.85:*:*:*:*:*:*:*",
    }]
    assert apercu.rejetes == [] and apercu.doublons == []


def test_les_composants_imbriques_sont_lus_et_les_champs_manquants_rejetes(tmp_path):
    chemin = _ecrire(tmp_path, _sbom([
        {"name": "racine-sans-editeur", "version": "1",
         "components": [
             {"name": "enfants", "version": "2", "publisher": "Atelier",
              "components": [{"name": "petit", "version": "3", "group": "Org"}]},
             {"name": "sans-version", "publisher": "Atelier"},
         ]},
    ]))

    apercu = sbom.preparer_import(chemin, [])

    assert {a["produit"] for a in apercu.candidats} == {"enfants", "petit"}
    assert [r.nom for r in apercu.rejetes] == [
        "racine-sans-editeur", "sans-version"]
    assert "éditeur absent" in apercu.rejetes[0].raison
    assert "version absente" in apercu.rejetes[1].raison
    assert apercu.total_lus == 4


def test_un_doublon_existant_ou_interne_est_ecarte_et_un_cpe_invalide_est_ignore(tmp_path):
    existants = [{"nom": "Mon Tomcat", "editeur": "Apache", "produit": "tomcat",
                  "version": "9.0.85"}]
    chemin = _ecrire(tmp_path, _sbom([
        {"name": "tomcat", "version": "9.0.85", "publisher": "Apache"},
        {"name": "neuf", "version": "1", "publisher": "Autre",
         "cpe": "cpe:2.3: invalide"},
        {"name": "neuf", "version": "1", "publisher": "Autre"},
    ]))

    apercu = sbom.preparer_import(chemin, existants)

    assert [a["produit"] for a in apercu.candidats] == ["neuf"]
    assert apercu.candidats[0]["cpe"] is None
    assert len(apercu.doublons) == 2 and len(apercu.avertissements) == 1
    assert existants == [{"nom": "Mon Tomcat", "editeur": "Apache", "produit": "tomcat",
                          "version": "9.0.85"}]


@pytest.mark.parametrize("donnees", [
    {},
    {"bomFormat": "SPDX", "specVersion": "1.5", "components": []},
    {"bomFormat": "CycloneDX", "components": []},
    {"bomFormat": "CycloneDX", "specVersion": "1.5"},
    {"bomFormat": "CycloneDX", "specVersion": "1.5", "components": {}},
])
def test_un_document_qui_n_est_pas_cyclonedx_est_refuse(tmp_path, donnees):
    chemin = _ecrire(tmp_path, donnees)

    with pytest.raises(ValueError, match="CycloneDX"):
        sbom.preparer_import(chemin, [])


def test_un_json_abime_ou_trop_volumineux_est_refuse(tmp_path, monkeypatch):
    abime = tmp_path / "abime.json"
    abime.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="illisible"):
        sbom.preparer_import(abime, [])

    chemin = _ecrire(tmp_path, _sbom([]))
    monkeypatch.setattr(exposition, "TAILLE_MAX_JSON", 10)
    with pytest.raises(ValueError, match="trop volumineux"):
        sbom.preparer_import(chemin, [])


def test_un_sbom_profond_ne_fait_pas_tomber_le_lecteur(tmp_path):
    chemin = tmp_path / "profond.json"
    chemin.write_text(
        '{"bomFormat":"CycloneDX","specVersion":"1.5","components":'
        + "[" * 5000 + "]" * 5000 + "}",
        encoding="utf-8")

    try:
        apercu = sbom.preparer_import(chemin, [])
    except ValueError as exc:
        # Les decodeurs C de certains Python levent RecursionError, convertie en erreur lisible.
        assert "illisible" in str(exc)
    else:
        # Ceux qui decodent l'entree tres profonde ne doivent pas la parcourir recursivement.
        assert apercu.total_lus == 0 and apercu.candidats == []


def test_l_apercu_n_ecrit_rien_et_la_confirmation_ajoute_le_lot(tmp_path):
    chemin = _ecrire(tmp_path, _sbom([
        {"name": "un", "version": "1", "publisher": "Atelier"},
        {"name": "deux", "version": "2", "publisher": "Atelier"},
    ]))
    actifs = []
    apercu = sbom.preparer_import(chemin, actifs)

    assert not exposition.chemin_actifs(tmp_path).exists()
    assert actifs == []
    lot = exposition.ajouter_actifs(actifs, apercu.candidats)
    exposition.enregistrer_actifs(tmp_path, lot)

    relus = exposition.charger_actifs(tmp_path)
    assert [a["produit"] for a in relus] == ["un", "deux"]
    assert all(a["id"].startswith("actif-") for a in relus)
    assert sbom.preparer_import(chemin, relus).nb_nouveaux == 0


def test_le_plafond_de_l_inventaire_refuse_le_lot_sans_ecrire(tmp_path):
    actifs = [{"nom": f"Actif {i}", "editeur": "Editeur", "produit": f"p{i}",
               "version": "1"} for i in range(exposition.MAX_ACTIFS)]
    apercu = sbom.ApercuImport(candidats=[{
        "nom": "Editeur plus", "editeur": "Editeur", "produit": "plus",
        "version": "1", "cpe": None}])

    with pytest.raises(ValueError, match="100 au plus"):
        exposition.ajouter_actifs(actifs, apercu.candidats)


def test_le_sbom_de_release_est_deterministe_et_complet(tmp_path):
    racine = Path(__file__).resolve().parent.parent
    script = racine / "tools" / "generer_sbom.py"
    sortie1, sortie2 = tmp_path / "un.cdx.json", tmp_path / "deux.cdx.json"

    for sortie in (sortie1, sortie2):
        resultat = subprocess.run(
            [sys.executable, str(script), "--sortie", str(sortie)],
            capture_output=True, text=True, encoding="utf-8", check=False)
        assert resultat.returncode == 0, resultat.stderr

    assert sortie1.read_bytes() == sortie2.read_bytes()
    document = json.loads(sortie1.read_text(encoding="utf-8"))
    assert document["bomFormat"] == "CycloneDX" and document["specVersion"] == "1.5"
    assert "timestamp" not in document["metadata"]
    assert document["metadata"]["component"]["version"] == version_app
    composants = document["components"]
    assert len(composants) == 26
    refs = [composant["bom-ref"] for composant in composants]
    assert len(set(refs)) == len(refs)
    noms = {composant["name"].lower().replace("_", "-") for composant in composants}
    assert {"requests", "feedparser", "reportlab", "pyinstaller", "cpython"} <= noms
    assert any(composant.get("name") == "Sec_Daily_report" for composant in composants)
    root_ref = document["metadata"]["component"]["bom-ref"]
    assert document["dependencies"][0]["ref"] == root_ref
    assert len(document["dependencies"][0]["dependsOn"]) == len(composants)
