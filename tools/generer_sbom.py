#!/usr/bin/env python3
"""Génère, sans dépendance externe, le SBOM CycloneDX JSON d'une release.

Le document décrit l'application, le moteur épinglé, le runtime Python qui a lancé la
commande et toutes les distributions du verrou de CI (le verrou mélange exécution, tests et
construction : le SBOM est celui de la chaîne de construction, pas seulement du binaire).
La sortie est déterministe : pas d'horodatage, composants triés et numéro de série dérivé
de la version. Aucun réseau n'est utilisé.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
import uuid
from pathlib import Path
from urllib.parse import quote

RACINE = Path(__file__).resolve().parent.parent
_PAQUET = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^ ;\\]+)")
_NOM_CANONIQUE = re.compile(r"[-_.]+")


def _purl(nom: str, version: str) -> str:
    canonique = _NOM_CANONIQUE.sub("-", nom).lower()
    return f"pkg:pypi/{canonique}@{quote(version, safe='')}"


def lire_verrou(chemin: Path) -> list[tuple[str, str]]:
    paquets: dict[tuple[str, str], tuple[str, str]] = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        trouve = _PAQUET.match(ligne)
        if trouve:
            nom, version = trouve.group(1), trouve.group(2)
            paquets[(nom.lower(), version)] = (nom, version)
    return [paquets[cle] for cle in sorted(paquets)]


def construire(version: str, paquets: list[tuple[str, str]], moteur: dict,
               python_version: str) -> dict:
    racine_ref = f"pkg:pypi/secdailybrief@{quote(version, safe='')}"
    composants: list[dict] = []
    refs: list[str] = []
    for nom, version_paquet in sorted(paquets, key=lambda p: (_NOM_CANONIQUE.sub("-", p[0]).lower(), p[1])):
        purl = _purl(nom, version_paquet)
        refs.append(purl)
        composants.append({
            "type": "library", "bom-ref": purl, "name": nom, "version": version_paquet,
            "purl": purl, "scope": "required",
            "properties": [{"name": "secdailybrief:source",
                            "value": "requirements-ci.lock"}],
        })
    commit = str(moteur.get("commit") or "")
    ref_moteur = f"urn:secdailybrief:engine:{commit or 'inconnu'}"
    ref_python = f"urn:secdailybrief:python:{python_version}"
    composants.append({
        "type": "application", "bom-ref": ref_moteur, "name": "Sec_Daily_report",
        "version": commit[:12] or "inconnu",
        "properties": [
            {"name": "secdailybrief:depot", "value": str(moteur.get("depot") or "")},
            {"name": "secdailybrief:commit", "value": commit},
            {"name": "secdailybrief:sha256", "value": str(moteur.get("sha256") or "")},
            {"name": "secdailybrief:source", "value": "vendor/engine.json"},
        ],
    })
    refs.extend([ref_moteur, ref_python])
    composants.append({
        "type": "platform", "bom-ref": ref_python, "name": "CPython",
        "version": python_version,
        "properties": [{"name": "secdailybrief:source", "value": "sys.version"}],
    })
    identifiant = uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"https://github.com/itsanewborn-GIT/SecDailyBrief/releases/tag/v{version}",
    )
    return {
        "bomFormat": "CycloneDX", "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{identifiant}", "version": 1,
        "metadata": {"component": {
            "type": "application", "bom-ref": racine_ref, "name": "SecDailyBrief",
            "version": version, "purl": racine_ref,
            "licenses": [{"license": {"id": "Apache-2.0"}}],
        }},
        "components": composants,
        "dependencies": [{"ref": racine_ref, "dependsOn": sorted(refs)}],
    }


def main(argv: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--sortie", required=True, type=Path,
                           help="chemin du SBOM CycloneDX JSON à écrire")
    analyseur.add_argument("--racine", type=Path, default=RACINE,
                           help="racine du dépôt SecDailyBrief")
    arguments = analyseur.parse_args(argv)
    racine = arguments.racine.resolve()
    version = tomllib.loads((racine / "pyproject.toml").read_text(encoding="utf-8")
                            )["project"]["version"]
    moteur = json.loads((racine / "vendor" / "engine.json").read_text(encoding="utf-8"))
    paquets = lire_verrou(racine / "requirements-ci.lock")
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    document = construire(version, paquets, moteur, python_version)
    destination = arguments.sortie
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(document, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8", newline="\n")
    print(f"SBOM CycloneDX {version} : {len(paquets) + 2} composants -> {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
