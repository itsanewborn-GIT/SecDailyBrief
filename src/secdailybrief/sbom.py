"""Import local et prudent d'un SBOM CycloneDX JSON.

Un SBOM décrit une composition, pas le parc réellement déployé : l'import ne contacte
aucun serveur et ne fait qu'alimenter l'inventaire déclaré, après aperçu et confirmation.
Les composants dont l'éditeur, le produit ou la version manquent sont rejetés avec leur
raison ; aucune valeur n'est inventée.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import exposition

MAX_PROFONDEUR = 50


@dataclass(frozen=True)
class Rejet:
    nom: str
    raison: str


@dataclass
class ApercuImport:
    candidats: list[dict] = field(default_factory=list)
    doublons: list[dict] = field(default_factory=list)
    rejetes: list[Rejet] = field(default_factory=list)
    avertissements: list[str] = field(default_factory=list)
    total_lus: int = 0

    @property
    def nb_nouveaux(self) -> int:
        return len(self.candidats)


def _texte(valeur) -> str:
    return str(valeur).strip() if isinstance(valeur, (str, int, float)) else ""


def _composant_propre(brut: dict) -> tuple[dict | None, str | None]:
    """Rend l'actif minimal ou la raison du rejet ; n'invente aucun éditeur."""
    nom_brut = _texte(brut.get("name"))
    version = _texte(brut.get("version"))
    fournisseur = brut.get("supplier")
    editeur = ""
    if isinstance(fournisseur, dict):
        editeur = _texte(fournisseur.get("name"))
    editeur = editeur or _texte(brut.get("publisher")) or _texte(brut.get("group"))
    if not editeur:
        return None, "éditeur absent (supplier, publisher ou group)"
    if not nom_brut:
        return None, "produit absent (name)"
    if not version:
        return None, "version absente"
    cpe = _texte(brut.get("cpe")) or None
    actif = {
        "nom": f"{editeur} {nom_brut}".strip(),
        "editeur": editeur,
        "produit": nom_brut,
        "version": version,
        "cpe": cpe,
    }
    if cpe and any(p.startswith("cpe :") for p in exposition.valider_actif(actif)):
        actif["cpe"] = None
    autres = [p for p in exposition.valider_actif(actif) if not p.startswith("cpe :")]
    if autres:
        return None, "valeur invalide (" + " ; ".join(autres) + ")"
    return actif, None


def _parcourir(composants):
    """Itère les composants et leurs sous-composants avec une borne de profondeur."""
    pile = [(composant, 1) for composant in reversed(composants) if isinstance(composant, dict)]
    while pile:
        composant, profondeur = pile.pop()
        yield composant
        if profondeur > MAX_PROFONDEUR:
            continue
        enfants = composant.get("components")
        if isinstance(enfants, list):
            pile.extend((enfant, profondeur + 1)
                        for enfant in reversed(enfants) if isinstance(enfant, dict))


def preparer_import(chemin: Path | str, actifs_existants: list[dict]) -> ApercuImport:
    """Lit un CycloneDX JSON et rend l'aperçu sans modifier l'inventaire."""
    chemin = Path(chemin)
    try:
        taille = chemin.stat().st_size
        if taille > exposition.TAILLE_MAX_JSON:
            raise ValueError("SBOM trop volumineux pour l'inventaire")
        with chemin.open("rb") as flux:
            brut = flux.read(exposition.TAILLE_MAX_JSON + 1)
        if len(brut) > exposition.TAILLE_MAX_JSON:
            raise ValueError("SBOM trop volumineux pour l'inventaire")
        donnees = json.loads(brut.decode("utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, RecursionError) as exc:
        raise ValueError(f"SBOM CycloneDX illisible : {exc}") from exc
    if not isinstance(donnees, dict) or donnees.get("bomFormat") != "CycloneDX":
        raise ValueError("SBOM CycloneDX attendu (bomFormat = CycloneDX)")
    if not isinstance(donnees.get("specVersion"), str):
        raise ValueError("SBOM CycloneDX sans specVersion")
    composants = donnees.get("components")
    if not isinstance(composants, list):
        raise ValueError("SBOM CycloneDX sans liste de composants")
    apercu = ApercuImport()
    connus = {(str(a.get("editeur") or "").strip().casefold(),
               str(a.get("produit") or "").strip().casefold(),
               str(a.get("version") or "").strip().casefold())
              for a in actifs_existants if isinstance(a, dict)}
    connus |= {(str(a.get("nom") or "").strip().casefold(),
                str(a.get("version") or "").strip().casefold())
               for a in actifs_existants if isinstance(a, dict)}
    vus = set(connus)
    for composant in _parcourir(composants):
        apercu.total_lus += 1
        actif, raison = _composant_propre(composant)
        if actif is None:
            nom = _texte(composant.get("name")) or "composant sans nom"
            apercu.rejetes.append(Rejet(nom=nom, raison=str(raison)))
            continue
        if _texte(composant.get("cpe")) and actif["cpe"] is None:
            apercu.avertissements.append(
                f"{actif['nom']} {actif['version']} : CPE invalide ignoré")
        cle = (actif["editeur"].casefold(), actif["produit"].casefold(),
               actif["version"].casefold())
        cle_nom = (actif["nom"].casefold(), actif["version"].casefold())
        if cle in vus or cle_nom in vus:
            apercu.doublons.append(actif)
            continue
        vus.add(cle)
        vus.add(cle_nom)
        apercu.candidats.append(actif)
    return apercu
