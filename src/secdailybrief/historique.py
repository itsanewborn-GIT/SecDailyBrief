"""Historique des exécutions, borné et lisible.

Le journal dit tout, ligne par ligne, mais personne ne l'ouvre pour savoir si le rapport est
parti hier. Ce fichier garde une ligne par exécution - date, mode, statut, durée - et
n'enregistre rien d'autre : c'est un résumé, pas une seconde source de vérité.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from pathlib import Path

from . import paths, plateforme, stockage

NOM = "historique.json"
#: Sept jours à neuf passages quotidiens (le rapport et huit alertes) font 63 entrées : la borne
#: précédente, 60, en tronquait une, donc la fenêtre de sept jours affichait six jours et demi.
MAX_ENTREES = 200
JOURS_AFFICHES = 7
_CANAL = re.compile(r"^[A-Za-z0-9_.:-]{1,40}$")
_ETATS_LIVRAISON = frozenset({"delivered", "failed", "skipped", "uncertain"})
_GRAVITE = {
    "noop": 0, "preview": 1, "ok": 2, "sent": 3, "degraded": 4,
    "deja_en_cours": 4, "reseau": 4, "delai": 4, "moteur": 4,
    "uncertain": 5, "refused": 5, "erreur": 6,
}


def chemin() -> Path:
    return paths.chemin_etat(NOM)


def charger() -> list[dict]:
    """Les entrées enregistrées, ou une liste vide si le fichier manque.

    La lecture prend le verrou que l'écriture tient : sous Windows, `os.replace` échoue pendant
    qu'un lecteur tient la destination ouverte, et le panneau lisait sans verrou - la lecture
    elle-même rendait parfois `PermissionError` que `charger()` avalait en « historique vide ».

    Un fichier présent mais illisible (droits, dossier à la place du fichier) lève `OSError` :
    « illisible » n'est pas « aucun historique », et l'appelant doit le dire.
    """
    with plateforme.verrou_fichier(chemin().with_suffix(".verrou")):
        return _lire()


def _lire() -> list[dict]:
    """Le contenu, sans prendre le verrou : l'écrivain le tient déjà."""
    try:
        donnees = json.loads(chemin().read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return []
    except (UnicodeDecodeError, json.JSONDecodeError):
        return []
    if not isinstance(donnees, list):
        return []
    return [entree for entree in donnees if isinstance(entree, dict)]


def enregistrer(statut: str, duree: float, mode: str,
                maintenant: datetime | None = None, origine: str = "",
                livraisons=()) -> None:
    """Ajoute une exécution. Écriture atomique et relue sous verrou.

    Deux processus peuvent lancer une exécution dans la même seconde (le planificateur et
    l'interface, par exemple). Sans fusion, l'historique affichait alors deux lignes au même
    horodatage et de statuts opposés, ce qui était illisible. Une ligne identique est donc
    fusionnée avec la plus grave, et l'origine dit qui a lancé quoi.

    La lecture et l'écriture se font sous un verrou pris par le système, relâché à la mort du
    processus : relire hors verrou faisait perdre une entrée quand deux écrivains se croisaient,
    et un verrou de fichier laissé par un processus tué n'existe plus.
    """
    moment = maintenant or datetime.now()
    horodatage = moment.isoformat(timespec="seconds")
    entree = {"date": horodatage, "statut": statut, "duree": round(duree, 1), "mode": mode,
              "origine": origine}
    propres = []
    for livraison in livraisons or ():
        canal = getattr(livraison, "canal", None)
        objet = getattr(livraison, "objet", None)
        etat = getattr(livraison, "etat", None)
        if (isinstance(canal, str) and _CANAL.fullmatch(canal)
                and isinstance(objet, str) and _CANAL.fullmatch(objet)
                and isinstance(etat, str) and etat in _ETATS_LIVRAISON):
            propres.append({"canal": canal, "objet": objet, "etat": etat})
    if propres:
        entree["livraisons"] = propres

    destination = chemin()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with plateforme.verrou_fichier(destination.with_suffix(".verrou")):
        entrees = _lire()
        precedente = entrees[-1] if entrees else None
        if (precedente and precedente.get("date") == horodatage
                and precedente.get("mode") == mode):
            # Même seconde, même mode : on garde le statut le plus grave et la durée la plus
            # longue.
            precedent = str(precedente.get("statut") or "")
            rang_nouveau = _GRAVITE.get(statut, 4)
            rang_precedent = _GRAVITE.get(precedent, 0 if not precedent else 4) \
                if precedent else 0
            if rang_nouveau >= rang_precedent:
                changement = rang_nouveau > rang_precedent or statut != precedent
                precedente["statut"] = statut
                if origine:
                    precedente["origine"] = origine
                if propres:
                    precedente["livraisons"] = propres
                elif changement:
                    precedente.pop("livraisons", None)
            precedente["duree"] = max(float(precedente.get("duree") or 0),
                                      round(duree, 1))
        else:
            entrees.append(entree)
        entrees = entrees[-MAX_ENTREES:]

        stockage.ecrire_atomique(
            destination, json.dumps(entrees, indent=2, ensure_ascii=False))


def recentes(jours: int = JOURS_AFFICHES, maintenant: datetime | None = None) -> list[dict]:
    """Les entrées des derniers jours, de la plus récente à la plus ancienne."""
    moment = maintenant or datetime.now()
    limite = moment - timedelta(days=jours)
    retenues: list[dict] = []
    for entree in charger():
        try:
            date = datetime.fromisoformat(str(entree["date"]))
        except (KeyError, TypeError, ValueError):
            continue
        if date >= limite:
            retenues.append(entree)
    return list(reversed(retenues))
