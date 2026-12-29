"""Tests du diagnostic d'exposition par version."""
from __future__ import annotations

import json

import pytest

from secdailybrief import exposition

CPE = "cpe:2.3:a:apache:tomcat:9.0.85:*:*:*:*:*:*:*"
PREFIXE = "cpe:2.3:a:apache:tomcat"


class _Reponse:
    def __init__(self, donnees, code=200):
        self._donnees, self.status_code = donnees, code

    def json(self):
        return self._donnees


class _Session:
    def __init__(self, repond):
        self.repond, self.appels = repond, []

    def get(self, url, params=None, timeout=None, headers=None):
        self.entetes = dict(headers or {})
        self.appels.append((url, dict(params or {})))
        return self.repond(url, params or {})


@pytest.fixture(autouse=True)
def _sans_attente_nvd(monkeypatch):
    monkeypatch.setattr(exposition, "PAUSE_NVD_SANS_CLE", 0)
    monkeypatch.setattr(exposition, "PAUSE_NVD_AVEC_CLE", 0)
    monkeypatch.setattr(exposition, "PAUSE_NVD_429", 0)
    monkeypatch.setattr(exposition, "_ETAT_NVD", {"dernier": 0.0})


def _cve_entree():
    return {
        "id": "CVE-2024-23672",
        "published": "2024-02-29T00:00:00.000",
        "descriptions": [{"lang": "en", "value": "Une description."}],
        "metrics": {
            "cvssMetricV31": [{"type": "Primary", "cvssData": {
                "baseScore": 6.3, "baseSeverity": "MEDIUM"}}],
            "ssvcV203": [{"ssvcData": {"options": [
                {"exploitation": "none"}, {"automatable": "no"},
                {"technicalImpact": "partial"}]}}],
        },
        "cisaExploitAdd": "2024-03-01",
        "cisaActionDue": "2024-03-22",
        "references": [
            {"url": "https://lists.apache.org/thread/x", "source": "security@apache.org",
             "tags": ["Vendor Advisory"]},
            {"url": "https://example.test/autre", "source": "x", "tags": ["Third Party Advisory"]},
        ],
        "configurations": [{"nodes": [{"cpeMatch": [{
            "vulnerable": True,
            "criteria": "cpe:2.3:a:apache:tomcat:*:*:*:*:*:*:*:*",
            "versionStartIncluding": "9.0.0", "versionEndExcluding": "9.0.86",
        }]}]}],
    }


def test_un_actif_valide_et_un_actif_incomplet():
    assert exposition.valider_actif(
        {"nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
         "version": "9.0.85"}) == []
    problemes = exposition.valider_actif({"nom": "x", "editeur": "apache"})
    assert any("produit" in p for p in problemes)
    assert any("version" in p for p in problemes)


def test_aller_retour_actifs(tmp_path):
    actifs = [{"nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
               "version": "9.0.85"}]
    exposition.enregistrer_actifs(tmp_path, actifs)

    assert exposition.charger_actifs(tmp_path)[0]["version"] == "9.0.85"
    assert exposition.charger_actifs(tmp_path / "autre") == []


def test_enregistrer_refuse_un_actif_invalide(tmp_path):
    with pytest.raises(ValueError):
        exposition.enregistrer_actifs(tmp_path, [{"nom": "x"}])


def test_le_cpe_pour_la_version_a_treize_champs():
    cpe = exposition.cpe_pour_version(PREFIXE, "9.0.85")

    assert cpe == CPE
    assert len(cpe.split(":")) == 13


def test_trouver_cpes_ne_garde_que_le_vendeur_et_le_produit_exacts():
    donnees = {"products": [
        {"cpe": {"cpeName": CPE}},
        {"cpe": {"cpeName": "cpe:2.3:a:apache:tomcat-coyote:9:*:*:*:*:*:*:*"}},
        {"cpe": {"cpeName": "cpe:2.3:a:other:tomcat:9:*:*:*:*:*:*:*"}},
    ]}
    session = _Session(lambda url, params: _Reponse(donnees))

    assert exposition.trouver_cpes(session, "Apache", "Tomcat") == [PREFIXE]


def test_versions_corrigees_lit_la_borne_de_la_configuration():
    entree = _cve_entree()

    assert exposition.versions_corrigees(entree, CPE) == ["9.0.86"]


def test_normaliser_cve_garde_kev_ssvc_et_avis_editeur():
    resultat = exposition.normaliser_cve(_cve_entree(), CPE)

    assert resultat["id"] == "CVE-2024-23672"
    assert resultat["cvss"] == 6.3 and resultat["severity"] == "MEDIUM"
    assert resultat["kev"] is True and resultat["kev_due"] == "2024-03-22"
    assert resultat["fixed_in"] == ["9.0.86"]
    assert resultat["ssvc"]["exploitation"] == "none"
    assert [a["url"] for a in resultat["vendor_advisories"]] == [
        "https://lists.apache.org/thread/x"]


def test_analyser_interroge_le_nvd_sur_le_cpe_de_la_version():
    def repond(url, params):
        if params.get("cpeMatchString"):
            return _Reponse({"totalResults": 1})
        if "/cpes/" in url:
            return _Reponse({"products": [{"cpe": {"cpeName": CPE}}]})
        assert params["cpeName"] == CPE
        return _Reponse({"totalResults": 1, "vulnerabilities": [{"cve": _cve_entree()}]})

    session = _Session(repond)
    resultat = exposition.analyser(session, {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85"})

    assert resultat["cpe"] == CPE
    assert resultat["total"] == 1 and resultat["cves"][0]["id"] == "CVE-2024-23672"


def test_une_panne_nvd_devient_une_erreur_lisible():
    def repond(url, params):
        return _Reponse({}, code=503)

    with pytest.raises(exposition.ErreurExposition) as leve:
        exposition.trouver_cpes(_Session(repond), "apache", "tomcat")

    assert "503" in str(leve.value)


def _cycles_tomcat():
    return [
        {"cycle": "11.0", "eol": False, "latest": "11.0.30"},
        {"cycle": "9.0", "eol": "2027-03-31", "latest": "9.0.125",
         "latestReleaseDate": "2026-12-03"},
        {"cycle": "8.5", "eol": "2024-03-31", "latest": "8.5.100"},
    ]


def test_le_cycle_eol_est_le_plus_long_prefixe_de_la_version():
    cycle = exposition.cycle_pour_version(_cycles_tomcat(), "9.0.85")

    assert cycle is not None and cycle["cycle"] == "9.0"
    assert exposition.cycle_pour_version(_cycles_tomcat(), "7.0.1") is None


def test_le_retard_de_patch_est_l_ecart_numerique_dans_le_cycle():
    cycle = exposition.cycle_pour_version(_cycles_tomcat(), "9.0.85")

    assert exposition.retard_de_patch("9.0.85", cycle) == 40
    assert exposition.retard_de_patch("9.0.125", cycle) == 0
    assert exposition.retard_de_patch("9.0.85-M1", cycle) is None


def test_infos_eol_lit_le_cycle_et_la_fin_de_vie():
    def repond(url, params):
        if url.endswith("/all.json"):
            return _Reponse(["tomcat", "tomcat-other"])
        return _Reponse(_cycles_tomcat())

    infos = exposition.infos_eol(_Session(repond), {
        "editeur": "apache", "produit": "tomcat", "version": "9.0.85"},
        aujourd_hui="2026-12-16")

    assert infos["slug"] == "tomcat" and infos["cycle"] == "9.0"
    assert infos["derniere_version"] == "9.0.125"
    assert infos["eol"] == "2027-03-31" and infos["en_fin_de_vie"] is False
    assert infos["retard"] == 40


def test_infos_eol_signale_une_fin_de_vie_depassee():
    def repond(url, params):
        if url.endswith("/all.json"):
            return _Reponse(["tomcat"])
        return _Reponse(_cycles_tomcat())

    infos = exposition.infos_eol(_Session(repond), {
        "editeur": "apache", "produit": "tomcat", "version": "8.5.10"},
        aujourd_hui="2026-12-16")

    assert infos["en_fin_de_vie"] is True
    assert infos["eol"] == "2024-03-31"


def test_analyser_ajoute_les_infos_eol():
    def repond(url, params):
        if params.get("cpeMatchString"):
            return _Reponse({"totalResults": 1})
        if url.endswith("/all.json"):
            return _Reponse(["tomcat"])
        if url.endswith("/tomcat.json"):
            return _Reponse(_cycles_tomcat())
        if "/cpes/" in url:
            return _Reponse({"products": [{"cpe": {"cpeName": CPE}}]})
        return _Reponse({"totalResults": 0, "vulnerabilities": []})

    resultat = exposition.analyser(_Session(repond), {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85"})

    assert resultat["eol"]["derniere_version"] == "9.0.125"
    assert "Derniere version du cycle 9.0" in exposition.rendre_texte(resultat)


def _resultat(cves=None, eol=None, total=None):
    return {"nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
            "version": "9.0.85", "cpe": CPE, "total": total if total is not None
            else len(cves or []), "cves": cves or [], "eol": eol or {}}


def test_le_niveau_est_critique_des_qu_une_cve_kev_touche_la_version():
    verdict = exposition.niveau_exposition(_resultat(cves=[
        {"id": "CVE-2024-1", "kev": True, "cvss": 6.3, "kev_due": "2024-03-22"}]))

    assert verdict["niveau"] == "critique"
    assert "CISA KEV" in verdict["raison"] and "2024-03-22" in verdict["raison"]


def test_le_niveau_suit_les_regles_eol_et_cvss():
    eleve = exposition.niveau_exposition(_resultat(
        cves=[{"id": "CVE-1", "kev": False, "cvss": 9.8}], eol={}))
    moyen = exposition.niveau_exposition(_resultat(
        cves=[{"id": "CVE-1", "kev": False, "cvss": 8.0}], eol={}))
    faible = exposition.niveau_exposition(_resultat(
        cves=[], eol={"cycle": "9.0", "derniere_version": "9.0.125",
                      "eol": "2027-03-31", "en_fin_de_vie": False, "retard": 0}))
    eol = exposition.niveau_exposition(_resultat(
        cves=[], eol={"en_fin_de_vie": True, "cycle": "8.5", "eol": "2024-03-31"}))

    assert eleve["niveau"] == "élevé"
    assert moyen["niveau"] == "moyen"
    assert faible["niveau"] == "faible"
    assert eol["niveau"] == "élevé"


def test_les_recommandations_viennent_des_faits_kev_eol_et_version():
    resultat = _resultat(cves=[{
        "id": "CVE-1", "kev": True, "kev_due": "2024-03-22", "cvss": 9.8}],
        eol={"derniere_version": "9.0.125", "cycle": "9.0", "retard": 40})

    actions = exposition.recommandations(resultat)

    assert "CISA KEV" in actions[0] and "2024-03-22" in actions[0]
    assert any("9.0.125" in a and "40" in a for a in actions)
    assert "niveau d'exposition" in exposition.resume_executif(resultat)


def test_les_cves_sont_triees_et_limitees_a_quinze_avec_le_total():
    cves = [{"id": f"CVE-2026-{i:04d}", "kev": False, "cvss": float(i)}
            for i in range(1, 21)]
    cves[7]["kev"] = True
    cves[7]["kev_due"] = "2026-12-31"

    texte = exposition.rendre_texte(_resultat(cves=cves, total=20))
    lignes = [l.strip() for l in texte.splitlines() if l.strip().startswith("CVE-")]

    assert len(lignes) == 15
    assert lignes[0].startswith("CVE-2026-0008")  # KEV d'abord
    assert "et 5 autres CVE non affichees (total 20)" in texte
    assert "Actions recommandees" in texte and "Resume :" in texte


def test_la_methode_nomme_les_requetes_nvd_et_endoflife():
    lignes = exposition.sources_et_methode(_resultat(
        eol={"slug": "tomcat", "cycle": "9.0"}))

    assert any("cpeName=" in l and CPE in l for l in lignes)
    assert any("endoflife.date/api/tomcat.json" in l for l in lignes)
    assert any("ssvcV203" in l for l in lignes)


def test_la_recherche_par_mots_cles_utilise_keyword_et_la_fenetre():
    from datetime import date

    vu = {}

    def repond(url, params):
        vu.update(params)
        return _Reponse({"totalResults": 1, "vulnerabilities": [{"cve": _cve_entree()}]})

    cves, total = exposition.cves_par_mots_cles(
        _Session(repond), "tomcat", jours=90, aujourd_hui=date(2026, 12, 16))

    assert total == 1 and cves[0]["id"] == "CVE-2024-23672"
    assert vu["keywordSearch"] == "tomcat"
    assert vu["pubStartDate"].startswith("2026-09-17")
    assert vu["pubEndDate"].startswith("2026-12-16")


def test_sans_cpe_le_controle_bascule_en_approximatif_sans_verdict():
    def repond(url, params):
        if "/cpes/" in url:
            return _Reponse({"products": []})
        return _Reponse({"totalResults": 1, "vulnerabilities": [{"cve": _cve_entree()}]})

    session = _Session(repond)
    resultat = exposition.analyser(session, {
        "nom": "Logiciel maison", "editeur": "editeur", "produit": "produit-maison",
        "version": "1.2.3"}, avec_eol=False)

    assert resultat["approximatif"] is True and resultat["cpe"] is None
    assert resultat["recherche"] == {"mots_cles": "produit-maison", "fenetre_jours": 90}
    assert exposition.niveau_exposition(resultat)["niveau"] == "non évalué"
    assert "approximatif" in exposition.recommandations(resultat)[0].lower()
    texte = exposition.rendre_texte(resultat)
    assert "MODE APPROXIMATIF" in texte and "NON ÉVALUÉ" in texte
    assert "keywordSearch=" in texte and "pas un verdict" in texte


def test_versions_corrigees_ne_prend_que_la_plage_de_la_version():
    entree = _cve_entree()
    entree["configurations"][0]["nodes"][0]["cpeMatch"] += [
        {"vulnerable": True, "criteria": "cpe:2.3:a:apache:tomcat:*:*:*:*:*:*:*:*",
         "versionStartIncluding": "8.5.0", "versionEndExcluding": "8.5.99"},
        {"vulnerable": True, "criteria": "cpe:2.3:a:apache:tomcat:*:*:*:*:*:*:*:*",
         "versionStartIncluding": "10.1.0", "versionEndExcluding": "10.1.19"},
        {"vulnerable": False, "criteria": "cpe:2.3:a:apache:tomcat:*:*:*:*:*:*:*:*",
         "versionStartIncluding": "9.0.0", "versionEndExcluding": "9.0.87"},
    ]

    assert exposition.versions_corrigees(entree, CPE) == ["9.0.86"]


def test_eol_true_est_une_fin_de_vie_sans_date():
    def repond(url, params):
        if url.endswith("/all.json"):
            return _Reponse(["jquery"])
        return _Reponse([{"cycle": "2", "eol": True, "latest": "2.2.4"}])

    infos = exposition.infos_eol(_Session(repond), {"produit": "jquery", "version": "2.2.4"},
                                 aujourd_hui="2026-12-16")

    assert infos["en_fin_de_vie"] is True and infos["eol_sans_date"] is True
    verdict = exposition.niveau_exposition(_resultat(cves=[], eol=infos))
    assert verdict["niveau"] == "élevé" and "None" not in verdict["raison"]


def test_donnees_incompletes_ne_concluent_pas_faible():
    sans_cvss = exposition.niveau_exposition(_resultat(
        cves=[{"id": "CVE-X", "kev": False, "cvss": None}], eol={"cycle": "9.0"}))
    eol_en_erreur = exposition.niveau_exposition(_resultat(
        cves=[], eol={"erreur": "NVD a répondu 503"}))

    assert sans_cvss["niveau"] == "non évalué"
    assert eol_en_erreur["niveau"] == "non évalué"


def test_version_absente_du_dictionnaire_cpe_est_refusee():
    def repond(url, params):
        if params.get("cpeMatchString"):
            return _Reponse({"totalResults": 0})
        return _Reponse({"products": [{"cpe": {"cpeName": CPE}}]})

    with pytest.raises(exposition.ErreurExposition) as leve:
        exposition.analyser(_Session(repond), {
            "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
            "version": "9.0.9999"}, avec_eol=False)

    assert "absente" in str(leve.value)


def test_429_est_reessaye_et_la_cle_est_envoyee():
    appels = []

    def repond(url, params):
        appels.append(1)
        if len(appels) == 1:
            return _Reponse({}, code=429)
        return _Reponse({"products": [{"cpe": {"cpeName": CPE}}]})

    session = _Session(repond)
    assert exposition.trouver_cpes(session, "apache", "tomcat", cle_api="ma-cle") == [PREFIXE]
    assert len(appels) == 2 and session.entetes.get("apiKey") == "ma-cle"


def test_la_temporisation_nvd_sans_cle_est_effective(monkeypatch):
    gestes = []
    monkeypatch.setattr(exposition, "PAUSE_NVD_SANS_CLE", 6.5)
    monkeypatch.setattr(exposition.time, "sleep", lambda secondes: gestes.append(secondes))
    monkeypatch.setattr(exposition.time, "monotonic", lambda: 100.0)
    exposition._ETAT_NVD["dernier"] = 100.0

    exposition._attendre_nvd("")

    assert gestes == [6.5]


def test_un_cpe_saisi_a_la_main_est_verifie_et_doit_correspondre_a_la_version():
    def repond(url, params):
        if params.get("cpeMatchString"):
            return _Reponse({"totalResults": 1})
        return _Reponse({"totalResults": 0, "vulnerabilities": []})

    resultat = exposition.analyser(_Session(repond), {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85", "cpe": CPE}, avec_eol=False)
    assert resultat["cpe"] == CPE

    with pytest.raises(exposition.ErreurExposition) as leve:
        exposition.analyser(_Session(lambda url, params: _Reponse({})), {
            "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
            "version": "9.0.85",
            "cpe": "cpe:2.3:a:apache:tomcat:9.0.86:*:*:*:*:*:*:*"}, avec_eol=False)
    assert "porte la version" in str(leve.value)

    def absent(url, params):
        return _Reponse({"totalResults": 0})

    with pytest.raises(exposition.ErreurExposition) as leve:
        exposition.analyser(_Session(absent), {
            "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
            "version": "9.0.9999",
            "cpe": "cpe:2.3:a:apache:tomcat:9.0.9999:*:*:*:*:*:*:*"}, avec_eol=False)
    assert "absente" in str(leve.value)


def test_les_actifs_sans_id_recovent_un_id_stable_sans_reecriture(tmp_path):
    chemin = exposition.chemin_actifs(tmp_path)
    chemin.write_text(json.dumps([{
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85",
    }]), encoding="utf-8")
    avant = chemin.read_bytes()

    premier = exposition.charger_actifs(tmp_path)
    second = exposition.charger_actifs(tmp_path)

    assert premier[0]["id"].startswith("actif-")
    assert premier == second
    assert chemin.read_bytes() == avant, "la lecture ne réécrit pas un fichier historique"
    exposition.enregistrer_actifs(tmp_path, premier)
    assert json.loads(chemin.read_text(encoding="utf-8"))[0]["id"] == premier[0]["id"]


def test_deux_ids_historiques_en_double_sont_distingues_au_chargement(tmp_path):
    chemin = exposition.chemin_actifs(tmp_path)
    chemin.write_text(json.dumps([
        {"id": "actif-double", "nom": "Tomcat un", "editeur": "apache",
         "produit": "tomcat", "version": "9.0.85"},
        {"id": "actif-double", "nom": "Tomcat deux", "editeur": "apache",
         "produit": "tomcat", "version": "9.0.86"},
    ]), encoding="utf-8")

    actifs = exposition.charger_actifs(tmp_path)

    assert actifs[0]["id"] == "actif-double"
    assert actifs[1]["id"] != actifs[0]["id"]
    assert len({a["id"] for a in actifs}) == 2


def test_ajouter_puis_mettre_a_jour_garde_l_id_et_invalide_un_cpe_ancien(tmp_path):
    actifs = [{
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85", "cpe": CPE,
    }]
    avec_id = exposition.ajouter_actif(actifs, {
        "nom": "Tomcat recette", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85",
    })
    identifiant = avec_id[0]["id"]

    modifies = exposition.mettre_a_jour_actif(avec_id, identifiant, {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.86", "cpe": CPE,
    })

    assert len(modifies) == 2, "mettre à jour ne crée pas une seconde ligne"
    assert modifies[0]["id"] == identifiant
    assert modifies[0]["version"] == "9.0.86"
    assert modifies[0]["cpe"] is None, "un CPE d'une autre version ne doit pas être conservé"
    assert modifies[1]["nom"] == "Tomcat recette"


def test_mettre_a_jour_garde_un_nouveau_cpe_saisi_pour_la_nouvelle_version():
    actifs = exposition.ajouter_actif([], {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85", "cpe": CPE,
    })
    nouveau_cpe = CPE.replace("9.0.85", "9.0.86")

    modifies = exposition.mettre_a_jour_actif(actifs, actifs[0]["id"], {
        **actifs[0], "version": "9.0.86", "cpe": nouveau_cpe,
    })

    assert modifies[0]["cpe"] == nouveau_cpe


def test_mettre_a_jour_invalide_le_cpe_si_editeur_ou_produit_change_aussi():
    actifs = exposition.ajouter_actif([], {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85", "cpe": CPE,
    })

    modifies = exposition.mettre_a_jour_actif(actifs, actifs[0]["id"], {
        **actifs[0], "editeur": "microsoft", "produit": "httpd",
    })

    assert modifies[0]["version"] == "9.0.85"
    assert modifies[0]["cpe"] is None


def test_les_doublons_nom_version_sont_refuses_meme_a_la_casse_pres():
    actifs = exposition.ajouter_actif([], {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85",
    })

    with pytest.raises(ValueError, match="nom et version en double"):
        exposition.ajouter_actif(actifs, {
            "nom": "  TOMCAT PROD ", "editeur": "apache", "produit": "tomcat",
            "version": "9.0.85",
        })


def test_des_doublons_historiques_peuvent_etre_assainis_un_par_un(tmp_path):
    chemin = exposition.chemin_actifs(tmp_path)
    identique = {
        "nom": "Tomcat prod", "editeur": "apache", "produit": "tomcat",
        "version": "9.0.85",
    }
    chemin.write_text(json.dumps([identique, identique, identique]), encoding="utf-8")
    actifs = exposition.charger_actifs(tmp_path)
    assert len(actifs) == 3 and len({a["id"] for a in actifs}) == 3

    exposition.enregistrer_actifs(tmp_path, actifs[1:])
    assert len(exposition.charger_actifs(tmp_path)) == 2
    exposition.enregistrer_actifs(tmp_path, exposition.charger_actifs(tmp_path)[1:])
    assert len(exposition.charger_actifs(tmp_path)) == 1

    avec_unique = exposition.ajouter_actif(
        [{**identique, "id": "actif-a"}, {**identique, "id": "actif-b"}],
        {"nom": "Autre actif", "editeur": "apache", "produit": "tomcat",
         "version": "9.0.86"},
    )
    assert len(avec_unique) == 3


def test_mettre_a_jour_un_identifiant_inconnu_est_refuse():
    with pytest.raises(ValueError, match="introuvable"):
        exposition.mettre_a_jour_actif([], "actif-inconnu", {
            "nom": "x", "editeur": "y", "produit": "z", "version": "1",
        })
