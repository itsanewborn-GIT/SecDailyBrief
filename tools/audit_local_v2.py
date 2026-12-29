#!/usr/bin/env python3
"""Préparer et valider un run d'audit local v2, sans réseau ni appel de modèle."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_RUN = "audit-local-v2/run"
SCHEMA_VALIDATION = "audit-local-v2/validation"
ROLES = ("securite", "logique", "qualite", "adversaire")
ID_PREFIXES = {
    "securite": "SEC-",
    "logique": "LOG-",
    "qualite": "QUA-",
    "adversaire": "ADV-",
}
CATEGORIES = {"security", "logic", "quality", "robustness"}
TYPES_CONSTAT = {
    "vulnerability_candidate", "functional_defect", "hardening", "quality", "hypothesis",
}
SEVERITES = {"critical", "major", "minor", "info"}
CONFIANCE = {"high", "medium", "low"}
CHAMPS_CONSTAT = {
    "id", "category", "claim_type", "severity", "confidence", "file", "line", "title",
    "evidence", "entry_point", "attack_path", "preconditions", "new_capability",
    "existing_equivalent", "test_proposal", "recommendation",
}
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")


class AuditLocalError(RuntimeError):
    """Entrée invalide ou opération Git impossible."""


def _git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise AuditLocalError(f"git {' '.join(args)} : {detail}")
    return result.stdout


def _commit(repo: Path, revision: str) -> str:
    raw = _git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}")
    return raw.decode("ascii").strip()


def preparer(depot: Path, base: str, tete: str, run_id: str, racine: Path) -> Path:
    """Fige un diff et ses métadonnées dans un nouveau dossier de run."""
    if not RUN_ID.fullmatch(run_id):
        raise AuditLocalError("run-id invalide : lettres, chiffres, point, tiret, underscore")
    repo = Path(depot).resolve()
    if not repo.is_dir():
        raise AuditLocalError(f"dépôt introuvable : {repo}")
    try:
        racine_repo = Path(_git(repo, "rev-parse", "--show-toplevel").decode("utf-8").strip())
    except (AuditLocalError, UnicodeDecodeError) as exc:
        raise AuditLocalError(f"pas un dépôt Git lisible : {repo}") from exc
    if racine_repo.resolve() != repo:
        raise AuditLocalError("--depot doit désigner la racine du dépôt Git")
    base_sha = _commit(repo, base)
    tete_sha = _commit(repo, tete)
    if base_sha == tete_sha:
        raise AuditLocalError("base et tête sont identiques : diff vide")
    resultat = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", base_sha, tete_sha],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if resultat.returncode != 0:
        raise AuditLocalError("la base n'est pas un ancêtre de la tête")
    verif = subprocess.run(
        ["git", "-C", str(repo), "diff", "--no-textconv", "--check", base_sha, tete_sha],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if verif.returncode != 0:
        detail = (verif.stdout + verif.stderr).decode("utf-8", errors="replace").strip()
        raise AuditLocalError(f"git diff --check échoue : {detail}")
    diff = _git(repo, "diff", "--no-ext-diff", "--no-textconv", base_sha, tete_sha)
    if not diff.strip():
        raise AuditLocalError("diff vide")
    bruts = _git(repo, "diff", "--name-only", "-z", base_sha, tete_sha)
    fichiers = [item.decode("utf-8", errors="strict") for item in bruts.split(b"\0") if item]
    run_dir = Path(racine).resolve() / run_id
    if run_dir.exists():
        raise AuditLocalError(f"le dossier de run existe déjà : {run_dir}")
    run_dir.mkdir(parents=True)
    (run_dir / "diff.patch").write_bytes(diff)
    run = {
        "schema": SCHEMA_RUN,
        "protocole": "audit-local-v2",
        "run_id": run_id,
        "cree_le_utc": datetime.now(timezone.utc).isoformat(),
        "depot": str(repo),
        "base": base_sha,
        "tete": tete_sha,
        "diff_sha256": hashlib.sha256(diff).hexdigest(),
        "fichiers_modifies": fichiers,
    }
    (run_dir / "run.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return run_dir


def _erreur(erreurs: list[str], source: str, message: str) -> None:
    erreurs.append(f"{source}: {message}")


def _sans_doublons(paires: list[tuple[str, object]]) -> dict[str, object]:
    """Refuse une clé JSON répétée au lieu de garder silencieusement la dernière."""
    resultat: dict[str, object] = {}
    for cle, valeur in paires:
        if cle in resultat:
            raise ValueError(f"clé JSON en double : {cle}")
        resultat[cle] = valeur
    return resultat


def _enum(constat: dict[str, object], champ: str, valeurs: set[str], source: str,
          erreurs: list[str]) -> None:
    valeur = constat.get(champ)
    if not isinstance(valeur, str) or valeur not in valeurs:
        _erreur(erreurs, source, f"{champ} hors contrat : {valeur!r}")


def _valider_constat(
    constat: object, source: str, suivis: set[str], identifiants: set[str],
    erreurs: list[str], prefixe: str | None = None,
) -> None:
    if not isinstance(constat, dict):
        _erreur(erreurs, source, "le constat n'est pas un objet")
        return
    fournis = set(constat)
    for champ in sorted(CHAMPS_CONSTAT - fournis):
        _erreur(erreurs, source, f"champ manquant : {champ}")
    for champ in sorted(fournis - CHAMPS_CONSTAT):
        _erreur(erreurs, source, f"champ inconnu : {champ}")
    for champ in CHAMPS_CONSTAT & fournis:
        if not isinstance(constat[champ], str) or not constat[champ].strip():
            _erreur(erreurs, source, f"{champ} doit être une chaîne non vide")
    identifiant = constat.get("id")
    if isinstance(identifiant, str):
        if len(identifiant.strip()) < 5:
            _erreur(erreurs, source, "id trop court (minimum cinq caractères)")
        if prefixe is not None and not identifiant.startswith(prefixe):
            _erreur(erreurs, source, f"id doit commencer par {prefixe}")
        if identifiant in identifiants:
            _erreur(erreurs, source, f"identifiant en double : {identifiant}")
        identifiants.add(identifiant)
    _enum(constat, "category", CATEGORIES, source, erreurs)
    _enum(constat, "claim_type", TYPES_CONSTAT, source, erreurs)
    _enum(constat, "severity", SEVERITES, source, erreurs)
    _enum(constat, "confidence", CONFIANCE, source, erreurs)
    fichier = constat.get("file")
    if isinstance(fichier, str):
        rel = fichier.replace("\\", "/")
        if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel) or ".." in rel.split("/"):
            _erreur(erreurs, source, f"chemin absolu ou remontant interdit : {fichier!r}")
        elif rel not in suivis:
            _erreur(erreurs, source, f"fichier non suivi au commit cible : {fichier!r}")


def _valider_rapport(
    role: str, rapport: object, tete: str, suivis: set[str], identifiants: set[str],
    erreurs: list[str],
) -> int:
    source = f"round1/{role}.json"
    if not isinstance(rapport, dict):
        _erreur(erreurs, source, "racine non objet")
        return 0
    requis = {"role", "reviewed_revision", "findings", "not_reviewed"}
    fournis = set(rapport)
    for champ in sorted(requis - fournis):
        _erreur(erreurs, source, f"champ manquant : {champ}")
    for champ in sorted(fournis - requis):
        _erreur(erreurs, source, f"champ inconnu : {champ}")
    if rapport.get("role") != role:
        _erreur(erreurs, source, f"role {rapport.get('role')!r} au lieu de {role!r}")
    revision = rapport.get("reviewed_revision")
    if not isinstance(revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision):
        _erreur(
            erreurs, source,
            "reviewed_revision doit être un SHA hexadécimal complet de 40 ou 64 chiffres",
        )
    elif revision != tete:
        _erreur(erreurs, source, "reviewed_revision ne correspond pas à la tête du run")
    findings = rapport.get("findings")
    if not isinstance(findings, list):
        _erreur(erreurs, source, "findings doit être une liste")
    else:
        if len(findings) > 3:
            _erreur(erreurs, source, "plus de trois constats : le rapport doit être resserré")
        for index, constat in enumerate(findings, start=1):
            _valider_constat(
                constat, f"{source} constat {index}", suivis, identifiants, erreurs,
                ID_PREFIXES.get(role),
            )
    non_lus = rapport.get("not_reviewed")
    if not isinstance(non_lus, list) or any(
        not isinstance(item, str) or not item.strip() for item in non_lus
    ):
        _erreur(erreurs, source, "not_reviewed doit être une liste de chaînes non vides")
    return len(findings) if isinstance(findings, list) else 0


def _valider_evidences(
    rapport: object,
    source: str,
    depot: Path,
    tete: str,
    suivis: set[str],
    contenus: dict[str, str | None],
    erreurs: list[str],
) -> None:
    """Refuse une evidence qui n'est pas un extrait contigu exact du fichier cible."""
    if not isinstance(rapport, dict):
        return
    findings = rapport.get("findings")
    if not isinstance(findings, list):
        return
    for index, constat in enumerate(findings, start=1):
        if not isinstance(constat, dict):
            continue
        fichier = constat.get("file")
        evidence = constat.get("evidence")
        if not isinstance(fichier, str) or not isinstance(evidence, str):
            continue
        rel = fichier.replace("\\", "/")
        if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel) or ".." in rel.split("/"):
            continue
        if rel not in suivis:
            continue
        if rel not in contenus:
            try:
                brut = _git(depot, "show", f"{tete}:{rel}")
            except AuditLocalError:
                contenus[rel] = None
            else:
                try:
                    texte = brut.decode("utf-8-sig")
                except UnicodeDecodeError:
                    contenus[rel] = None
                else:
                    contenus[rel] = texte.replace("\r\n", "\n").replace("\r", "\n")
        contenu = contenus[rel]
        if contenu is None:
            _erreur(
                erreurs,
                f"{source} constat {index}",
                "fichier nommé non lisible en UTF-8 : evidence non vérifiable",
            )
            continue
        extrait = evidence.replace("\r\n", "\n").replace("\r", "\n").strip()
        if extrait and extrait not in contenu:
            _erreur(
                erreurs,
                f"{source} constat {index}",
                "evidence n'est pas un extrait exact du fichier nommé "
                "(un seul bloc contigu, sans étiquette ni prose)",
            )


def valider(run_dir: Path) -> tuple[bool, list[str], dict]:
    """Valide les quatre rapports du premier tour et écrit validation.json."""
    run_dir = Path(run_dir).resolve()
    try:
        run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise AuditLocalError(f"run.json illisible : {exc}") from exc
    if run.get("schema") != SCHEMA_RUN or run.get("protocole") != "audit-local-v2":
        raise AuditLocalError("run.json n'est pas un run audit-local-v2")
    depot = Path(run["depot"])
    tete = run["tete"]
    diff = _git(depot, "diff", "--no-ext-diff", "--no-textconv", run["base"], tete)
    if hashlib.sha256(diff).hexdigest() != run.get("diff_sha256"):
        raise AuditLocalError("le diff live ne correspond plus à l'empreinte du run")
    try:
        diff_fige = (run_dir / "diff.patch").read_bytes()
    except OSError as exc:
        raise AuditLocalError(f"diff.patch illisible : {exc}") from exc
    if hashlib.sha256(diff_fige).hexdigest() != run.get("diff_sha256"):
        raise AuditLocalError("diff.patch a été modifié depuis la préparation du run")
    suivis = {
        item.decode("utf-8", errors="strict")
        for item in _git(depot, "ls-tree", "-r", "--name-only", "-z", tete).split(b"\0")
        if item
    }
    erreurs: list[str] = []
    identifiants: set[str] = set()
    contenus: dict[str, str | None] = {}
    par_role: dict[str, int] = {}
    for role in ROLES:
        chemin = run_dir / "round1" / f"{role}.json"
        if not chemin.is_file():
            _erreur(erreurs, f"round1/{role}.json", "rapport absent")
            continue
        try:
            rapport = json.loads(
                chemin.read_text(encoding="utf-8-sig"), object_pairs_hook=_sans_doublons
            )
        except (OSError, ValueError) as exc:
            _erreur(erreurs, f"round1/{role}.json", f"JSON illisible : {exc}")
            continue
        par_role[role] = _valider_rapport(role, rapport, tete, suivis, identifiants, erreurs)
        _valider_evidences(
            rapport, f"round1/{role}.json", depot, tete, suivis, contenus, erreurs
        )
    sortie = {
        "schema": SCHEMA_VALIDATION,
        "valide": not erreurs,
        "tete": tete,
        "constats_par_role": par_role,
        "total_constats": sum(par_role.values()),
        "erreurs": erreurs,
    }
    (run_dir / "validation.json").write_text(
        json.dumps(sortie, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return not erreurs, erreurs, sortie


def main(argv: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    sous = parseur.add_subparsers(dest="commande", required=True)
    prep = sous.add_parser("preparer", help="figer diff et métadonnées d'un run")
    prep.add_argument("--depot", required=True)
    prep.add_argument("--base", required=True)
    prep.add_argument("--tete", required=True)
    prep.add_argument("--run-id", required=True)
    prep.add_argument("--racine", required=True)
    val = sous.add_parser("valider", help="valider les quatre rapports du premier tour")
    val.add_argument("--run", required=True)
    args = parseur.parse_args(argv)
    try:
        if args.commande == "preparer":
            chemin = preparer(
                Path(args.depot), args.base, args.tete, args.run_id, Path(args.racine)
            )
            print(f"Run prêt : {chemin}")
            print(f"Diff figé : {chemin / 'diff.patch'}")
            return 0
        ok, erreurs, sortie = valider(Path(args.run))
        if erreurs:
            print(f"INVALIDE : {len(erreurs)} erreur(s)")
            for erreur in erreurs:
                print(f"- {erreur}")
            return 1
        print(f"VALIDE : {sortie['total_constats']} constat(s) dans quatre rapports")
        return 0
    except AuditLocalError as exc:
        print(f"ERREUR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
