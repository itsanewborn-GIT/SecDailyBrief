"""Adaptateur typé du dernier événement de run écrit par le moteur épinglé.

Le journal reste la trace humaine ; cet événement est le contrat machine, versionné. Un
champ absent ou d'un type inattendu rend l'événement illisible plutôt que de fabriquer un
statut. L'adaptateur n'ouvre aucun réseau et ne conserve ni URL, ni adresse, ni corps.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

SCHEMA = "secdailybrief.run"
VERSION = 1
MODES = frozenset({"daily", "alert", "preview"})
STATUTS = frozenset({"sent", "noop", "preview", "degraded", "uncertain", "refused"})
ETATS_LIVRAISON = frozenset({"delivered", "failed", "skipped", "uncertain"})
CHAMPS_SOURCES = ("attempted", "ok", "error", "cache", "not_configured", "disabled")


@dataclass(frozen=True)
class Livraison:
    canal: str
    objet: str
    etat: str


@dataclass(frozen=True)
class EvenementRun:
    schema: str
    version: int
    mode: str
    status: str
    exit_code: int
    reason: str | None
    duration_ms: int
    started_at: str
    finished_at: str
    edition_id: str | None
    sources: dict[str, int]
    db_ouvert: bool
    db_schema_version: int | None
    deliveries: tuple[Livraison, ...]


def _entier(valeur) -> int | None:
    return valeur if isinstance(valeur, int) and not isinstance(valeur, bool) else None


def _texte_ou_none(valeur) -> str | None:
    if valeur is None:
        return None
    return valeur if isinstance(valeur, str) else None


def depuis_dict(donnees) -> EvenementRun | None:
    """Valide strictement le contrat ; None si la version ou la forme ne correspond pas."""
    if not isinstance(donnees, dict):
        return None
    version = donnees.get("version")
    if (donnees.get("schema") != SCHEMA or type(version) is not int
            or version != VERSION):
        return None
    mode, status = donnees.get("mode"), donnees.get("status")
    if (not isinstance(mode, str) or not isinstance(status, str)
            or mode not in MODES or status not in STATUTS):
        return None
    exit_code = _entier(donnees.get("exit_code"))
    duration_ms = _entier(donnees.get("duration_ms"))
    if exit_code is None or duration_ms is None or duration_ms < 0:
        return None
    debut, fin = donnees.get("started_at"), donnees.get("finished_at")
    if not isinstance(debut, str) or not isinstance(fin, str):
        return None
    raison = donnees.get("reason")
    if raison is not None and not isinstance(raison, str):
        return None
    edition = donnees.get("edition_id")
    if edition is not None and not isinstance(edition, str):
        return None
    sources_brutes = donnees.get("sources")
    if not isinstance(sources_brutes, dict):
        return None
    sources: dict[str, int] = {}
    for cle in CHAMPS_SOURCES:
        valeur = _entier(sources_brutes.get(cle))
        if valeur is None or valeur < 0:
            return None
        sources[cle] = valeur
    db = donnees.get("db")
    if not isinstance(db, dict) or not isinstance(db.get("open"), bool):
        return None
    version_db = db.get("schema_version")
    if version_db is not None and _entier(version_db) is None:
        return None
    if version_db is not None:
        version_db = _entier(version_db)
    livraisons = donnees.get("deliveries", [])
    if not isinstance(livraisons, list):
        return None
    propres: list[Livraison] = []
    for brute in livraisons:
        if not isinstance(brute, dict):
            return None
        canal, objet, etat = brute.get("canal"), brute.get("objet"), brute.get("etat")
        if (not isinstance(canal, str) or not canal
                or not isinstance(objet, str) or not objet
                or not isinstance(etat, str) or etat not in ETATS_LIVRAISON):
            return None
        propres.append(Livraison(canal, objet, etat))
    return EvenementRun(
        schema=SCHEMA, version=VERSION, mode=mode, status=status,
        exit_code=exit_code, reason=raison, duration_ms=duration_ms,
        started_at=debut, finished_at=fin, edition_id=edition,
        sources=sources, db_ouvert=db["open"], db_schema_version=version_db,
        deliveries=tuple(propres),
    )


def lire(chemin: Path | str) -> EvenementRun | None:
    """Lit un événement borné ; toute erreur de lecture ou de contrat rend None."""
    chemin = Path(chemin)
    try:
        if chemin.stat().st_size > 256_000:
            return None
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError, RecursionError):
        return None
    return depuis_dict(donnees)
