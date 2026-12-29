"""La relecture qui peut être mécanisée, pour qu'elle tourne à chaque commit.

Cinq remarques d'une revue de `app.py` sont arrivées sur Reddit : champs de secrets en clair,
validation absente, variable d'environnement mal nommée, effacement incomplet, coquille dans un
commentaire. Aucune ne cassait un test.

Tout ce qui s'y prête est vérifié ici, à chaque exécution de la suite. Ce qui ne s'y prête pas
(fautes de logique, commentaire qui ne décrit plus le code) reste une relecture, déléguée à un
lecteur neuf avant le tag, comme `docs/RELEASE.md` le décrit.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src" / "secdailybrief"

#: Seuls ces champs liés à une variable peuvent rester lisibles à l'écran.
ENTREES_EN_CLAIR = {
    ("app.py", "variable"),                   # tableau des versions
    ("app.py", "var_nom"),                    # edition : nom, jamais un secret
    ("app.py", "var_titre"),
    ("app.py", "var_destinataire"),
    ("app.py", "var_fenetre"),
    ("app.py", "var_heure"),
    ("assistant.py", "self.var_expediteur"),
    ("assistant.py", "self.var_destinataire"),
    ("assistant.py", "self.var_stack_nom"),
    ("assistant.py", "self.var_stack_mots"),
    ("assistant.py", "self.var_heure"),
    ("assistant.py", "self.var_fenetre"),
    ("assistant.py", "self.var_telegram_chat"),
    ("assistant.py", "self.var_bluesky_identifier"),   # pseudonyme public, pas un secret
}


def _fichiers() -> list[Path]:
    return sorted(SRC.glob("*.py"))


def _entrees_non_masquees(fichier: Path, texte: str) -> list[str]:
    """Champs `Entry` liés à une variable sans `show`, hors liste des champs lisibles."""
    fautes = []
    for noeud in ast.walk(ast.parse(texte)):
        if not isinstance(noeud, ast.Call):
            continue
        fonction = noeud.func
        if not (isinstance(fonction, ast.Attribute) and fonction.attr == "Entry"
                and isinstance(fonction.value, ast.Name)
                and fonction.value.id in ("tk", "ttk")):
            continue
        masque = any(
            mot.arg == "show" and isinstance(mot.value, ast.Constant)
            and isinstance(mot.value.value, str) and bool(mot.value.value)
            for mot in noeud.keywords)
        variable = next((ast.unparse(mot.value) for mot in noeud.keywords
                         if mot.arg == "textvariable"), None)
        if masque or variable is None:
            continue
        if (fichier.name, variable) in ENTREES_EN_CLAIR:
            continue
        fautes.append(f"{fichier.name}:{noeud.lineno} textvariable={variable}")
    return fautes


def test_aucune_entree_de_secret_n_est_en_clair():
    """Tout champ lié à une variable est masqué, sauf les rares champs non secrets listés."""
    en_clair = []
    for fichier in _fichiers():
        en_clair.extend(_entrees_non_masquees(
            fichier, fichier.read_text(encoding="utf-8")))
    assert not en_clair, "champ de secret sans show= :\n" + "\n".join(en_clair)


@pytest.mark.parametrize("ligne", [
    "ttk.Entry(cadre, textvariable=self.var_mot_de_passe).grid()",
    "ttk.Entry(rangee, textvariable=self.var_vulncheck).pack()",
    "ttk.Entry(canaux, textvariable=self.var_slack).grid()",
    "ttk.Entry(rangee, textvariable=variable).pack()",
])
def test_la_sonde_signale_un_secret_sans_show(tmp_path, monkeypatch, ligne):
    """m-3 (audit du 20 décembre) : mot de passe, jetons d'API et boucle générique aussi."""
    fichier = tmp_path / "assistant.py"
    fichier.write_text(ligne + "\n", encoding="utf-8")
    monkeypatch.setitem(globals(), "_fichiers", lambda: [fichier])

    with pytest.raises(AssertionError, match="champ de secret sans show"):
        test_aucune_entree_de_secret_n_est_en_clair()


def test_aucun_secret_n_est_journalise():
    """Un jeton écrit dans le journal l'est aussi dans les sauvegardes et les rapports de bug."""
    fautes = []
    for fichier in _fichiers():
        for numero, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1):
            if not re.search(r"journal\.(info|warning|error|debug|log)\(", ligne):
                continue
            if re.search(r"password|token|jeton|api_key", ligne, re.I):
                fautes.append(f"{fichier.name}:{numero} {ligne.strip()[:90]}")
    assert not fautes, "secret potentiellement journalise :\n" + "\n".join(fautes)


def test_les_variables_d_environnement_sont_en_majuscules():
    """SECDailyBrief_PAGE au milieu de SDB_* : la convention existait, une exception s'y cachait."""
    #: Noms herites, lus par compatibilite et declares ici une seule fois.
    HERITES = {"SECDailyBrief_PAGE": "ancien nom de SDB_PAGE, lu pour les scripts existants"}
    exceptions = []
    for fichier in _fichiers() + [SRC.parent.parent / "tools" / "audit_sortie.py"]:
        if not fichier.is_file():
            continue
        for numero, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1):
            for nom in re.findall(r"os\.environ(?:\.get)?\(?[\"']([^\"']+)[\"']", ligne):
                if nom != nom.upper() and nom not in HERITES:
                    exceptions.append(f"{fichier.name}:{numero} {nom}")
    assert not exceptions, "variable d'environnement en casse mixte :\n" + "\n".join(exceptions)


def test_les_exceptions_avalees_sont_declarees():
    """`except Exception: pass` masque une panne : chaque cas doit porter sa justification."""
    #: Les emplacements ou l'absence de tache, de verrou ou de fichier n'est pas une erreur.
    TOLERES = {
        "app.py", "doctor.py", "engine.py", "updates.py", "schedule.py", "secrets.py",
        "planificateur_linux.py", "logging_setup.py",
    }
    muettes = []
    for fichier in _fichiers():
        texte = fichier.read_text(encoding="utf-8")
        for noeud in ast.walk(ast.parse(texte)):
            if not isinstance(noeud, ast.ExceptHandler):
                continue
            corps = noeud.body
            silencieux = all(isinstance(l, ast.Pass) for l in corps)
            if not silencieux:
                continue
            ligne = texte.splitlines()[noeud.lineno - 1]
            # Le code marque deja ses captures volontaires par un noqa : c'est cette marque,
            # et non le nom du fichier, qui vaut justification.
            if "noqa" in ligne or fichier.name in TOLERES:
                continue
            muettes.append(f"{fichier.name}:{noeud.lineno}")
    assert not muettes, "exception avalee sans justification :\n" + "\n".join(muettes)


def test_aucune_coquille_connue_dans_les_commentaires():
    """`endor/` pour `vendor/` : une faute dans un commentaire, jamais dans une assertion."""
    fautes = []
    for fichier in _fichiers():
        for numero, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1):
            if not ligne.strip().startswith("#") and '"""' not in ligne:
                continue
            # « vendor/ » contient « endor/ » : la coquille se cherche sans le v devant.
            if re.search(r"(?<!v)endor/", ligne):
                fautes.append(f"{fichier.name}:{numero} endor/")
            for faute in ("functionne", "existte"):
                if faute in ligne:
                    fautes.append(f"{fichier.name}:{numero} {faute}")
    assert not fautes, "coquille dans un commentaire :\n" + "\n".join(fautes)
