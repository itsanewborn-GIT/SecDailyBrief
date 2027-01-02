"""Récupère le moteur depuis le dépôt public, à un commit épinglé, et vérifie son intégrité.

Le moteur n'est pas copié à la main : il est téléchargé à un SHA de commit précis, son
empreinte est enregistrée dans vendor/engine.json, et `--verify` rejoue le contrôle à tout
moment. Un fichier modifié à la main ne correspond plus au verrou - c'est le garde-fou
contre une retouche accidentelle de vendor/veille.py.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEPOT = "itsanewborn-GIT/Sec_Daily_report-"
# L'API Contents accepte un PAT fin granulaire (Contents: Read) et le mode brut renvoie
# exactement les octets du blob, comme raw.githubusercontent.com pour un depot public.
URL = "https://api.github.com/repos/{depot}/contents/veille.py?ref={sha}"
API_COMPARE = "https://api.github.com/repos/{depot}/compare/main...{sha}"
API_TETE = "https://api.github.com/repos/{depot}/commits/main"
RACINE = Path(__file__).resolve().parent.parent
VENDOR = RACINE / "vendor"
FICHIER = VENDOR / "veille.py"
VERROU = VENDOR / "engine.json"


def empreinte(donnees: bytes) -> str:
    return hashlib.sha256(donnees).hexdigest()


def telecharger(sha: str) -> bytes:
    entetes = {"User-Agent": "SecDailyBrief-build"}
    jeton = os.environ.get("GITHUB_TOKEN", "").strip()
    if jeton:
        # Sans jeton, le depot prive et son API repondent 404 : origine non verifiee.
        entetes["Authorization"] = f"Bearer {jeton}"
    entetes["Accept"] = "application/vnd.github.raw+json"
    requete = urllib.request.Request(URL.format(depot=DEPOT, sha=sha), headers=entetes)
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return reponse.read()


def _entetes_api() -> dict[str, str]:
    """Entetes de l'API GitHub, avec le jeton quand il existe (limite de 60 requetes/heure)."""
    entetes = {"User-Agent": "SecDailyBrief-build", "Accept": "application/vnd.github+json"}
    jeton = os.environ.get("GITHUB_TOKEN", "").strip()
    if jeton:
        entetes["Authorization"] = f"Bearer {jeton}"
    return entetes


def sur_main(sha: str) -> bool:
    """Vrai si `sha` est `main` ou l'un de ses ancetres.

    `raw.githubusercontent.com` sert aussi les tetes de PR et les commits de fork : sans ce
    controle, un couple vendor/ pointant un commit absent de main passait `--reseau` (C-1).
    Le statut de `compare` est `identical` ou `behind` pour un ancetre, `ahead` ou `diverged`
    sinon ; un commit inconnu leve, et l'appelant refuse (echec ferme).
    """
    requete = urllib.request.Request(
        API_COMPARE.format(depot=DEPOT, sha=sha), headers=_entetes_api())
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        donnees = json.loads(reponse.read().decode("utf-8"))
    return donnees.get("status") in ("identical", "behind")


def enregistrer(sha: str, donnees: bytes) -> None:
    VENDOR.mkdir(parents=True, exist_ok=True)
    FICHIER.write_bytes(donnees)
    # Écrit en octets, pas en mode texte : `write_text` traduit `\n` en `\r\n` sous Windows,
    # et le verrou partait alors avec des fins de ligne qui dépendaient du poste.
    VERROU.write_bytes((json.dumps({
        "depot": DEPOT,
        "commit": sha,
        "sha256": empreinte(donnees),
        "octets": len(donnees),
        "recupere_le": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def _tete_par_git() -> str:
    """Tete de `main` lue par `git ls-remote` : le protocole git, sans limite d'API."""
    sortie = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{DEPOT}", "refs/heads/main"],
        capture_output=True, text=True, timeout=45, check=True).stdout
    return sortie.split()[0] if sortie.split() else ""


def _tete_par_api() -> str:
    requete = urllib.request.Request(API_TETE.format(depot=DEPOT), headers=_entetes_api())
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        donnees = json.loads(reponse.read().decode("utf-8"))
    return str(donnees.get("sha", ""))


def tete_amont() -> str:
    """Commit de tete de `main` du depot du moteur, a l'instant du controle.

    `git ls-remote` d'abord : l'API non authentifiee plafonne a 60 appels par heure et par IP,
    or les machines de CI partagent leurs adresses. Un plafond atteint ne doit pas se lire
    comme un moteur a jour, ni faire rougir un controle qui n'a rien mesure — mais il ne doit
    pas non plus faire echouer a tort, d'ou la lecture par le protocole git, qui n'a pas cette
    limite.
    """
    try:
        sha = _tete_par_git()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        log = getattr(exc, "stderr", None) or exc
        print(f"  lecture par git impossible ({log}), tentative par l'API", file=sys.stderr)
        sha = _tete_par_api()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError(f"tete de main illisible : {sha!r}")
    return sha


def _fonctions(source: str) -> dict[str, str]:
    """Empreinte structurelle par fonction, insensible aux commentaires et aux espaces."""
    empreintes: dict[str, str] = {}
    for noeud in ast.walk(ast.parse(source)):
        if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
            empreintes[noeud.name] = ast.dump(noeud)
    return empreintes


def ecart() -> int:
    """Echoue des que le moteur epingle n'est plus la tete de `main`.

    Deux questions differentes, deux controles : `--verify` dit si le fichier local est
    intact, `--ecart` dit s'il est encore d'actualite. Un fichier parfaitement intact peut
    decrire un moteur de trois jours.
    """
    if not VERROU.exists() or not FICHIER.exists():
        print("vendor/veille.py ou vendor/engine.json manquant : lancer --sha <commit>",
              file=sys.stderr)
        return 1
    verrou = json.loads(VERROU.read_text(encoding="utf-8-sig"))
    epingle = str(verrou.get("commit", ""))
    if not re.fullmatch(r"[0-9a-f]{40}", epingle):
        print(f"verrou engine.json : commit epingle invalide ({epingle!r})", file=sys.stderr)
        return 1
    try:
        tete = tete_amont()
    except (OSError, ValueError) as exc:
        print(f"Amont injoignable, ecart non mesurable : {exc}", file=sys.stderr)
        return 1
    if tete == epingle:
        print(f"OK: vendor epingle sur la tete de {DEPOT}/main ({epingle[:12]})")
        return 0

    print("Le moteur a bouge depuis l'epinglage.", file=sys.stderr)
    print(f"  epingle : {epingle}", file=sys.stderr)
    print(f"  amont   : {tete}", file=sys.stderr)
    # Un fichier local qui ne correspond pas a son propre verrou rendrait la comparaison
    # trompeuse : on annonce alors « 0 fonction absente » sur un fichier qui n'est pas celui
    # du commit epingle. Le dire vaut mieux que laisser lire un ecart nul.
    if empreinte(FICHIER.read_bytes()) != str(verrou.get("sha256", "")):
        print("  attention : vendor/veille.py ne correspond pas a l'empreinte du verrou,",
              file=sys.stderr)
        print("  l'ecart ci-dessous compare l'amont au fichier present, pas au commit epingle",
              file=sys.stderr)
    try:
        amont = _fonctions(telecharger(tete).decode("utf-8"))
        local = _fonctions(FICHIER.read_text(encoding="utf-8"))
        manquantes = sorted(set(amont) - set(local))
        divergentes = sorted(nom for nom in set(amont) & set(local) if amont[nom] != local[nom])
        print(f"  fonctions presentes en amont et absentes ici : {len(manquantes)}", file=sys.stderr)
        if manquantes:
            print(f"    {', '.join(manquantes[:12])}{' ...' if len(manquantes) > 12 else ''}",
                  file=sys.stderr)
        print(f"  fonctions presentes des deux cotes mais differentes : {len(divergentes)}",
              file=sys.stderr)
        if divergentes:
            print(f"    {', '.join(divergentes[:12])}{' ...' if len(divergentes) > 12 else ''}",
                  file=sys.stderr)
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"  comparaison des fonctions impossible : {exc}", file=sys.stderr)
    print("  resynchroniser : python tools/fetch_engine.py --sha " + tete, file=sys.stderr)
    print("  puis mettre a jour les compteurs du README et les valeurs epinglees des tests",
          file=sys.stderr)
    return 1


def verifier(avec_reseau: bool = False) -> int:
    """Vérifie le fichier présent contre le verrou, puis, si demandé, contre l'amont.

    Sans `--reseau`, le contrôle ne dit rien de l'origine : il compare deux fichiers du même
    commit. Le commit épinglé, lui, est immuable chez GitHub, et c'est la seule ancre qui ne
    soit pas le fichier voisin.
    """
    if not VERROU.exists() or not FICHIER.exists():
        print("vendor/veille.py ou vendor/engine.json manquant : lancer --sha <commit>",
              file=sys.stderr)
        return 1
    verrou = json.loads(VERROU.read_text(encoding="utf-8-sig"))
    attendu = str(verrou.get("sha256", ""))
    epingle = str(verrou.get("commit", ""))
    if not re.fullmatch(r"[0-9a-f]{64}", attendu):
        print("verrou engine.json : sha256 invalide", file=sys.stderr)
        return 1
    if not re.fullmatch(r"[0-9a-f]{40}", epingle):
        print(f"verrou engine.json : commit epingle invalide ({epingle!r})", file=sys.stderr)
        return 1
    reel = empreinte(FICHIER.read_bytes())
    if attendu != reel:
        print(f"Empreinte differente de celle du verrou.\n  attendu : {attendu}\n  reel    : {reel}",
              file=sys.stderr)
        return 1
    taille = FICHIER.stat().st_size
    if verrou.get("octets") != taille:
        print(f"Taille differente du verrou : {verrou.get('octets')} annonces, {taille} sur disque",
              file=sys.stderr)
        return 1
    if avec_reseau:
        try:
            fichier_amont = telecharger(epingle)
        except (OSError, ValueError) as exc:
            print(f"Telechargement du moteur impossible, origine non verifiee : {exc}",
                  file=sys.stderr)
            return 1
        try:
            sur_main_amont = sur_main(epingle)
        except (OSError, ValueError) as exc:
            print(f"Controle d'origine API impossible, origine non verifiee : {exc}",
                  file=sys.stderr)
            return 1
        if not sur_main_amont:
            print(f"Le commit {epingle} n'est pas sur main de {DEPOT}", file=sys.stderr)
            return 1
        amont = empreinte(fichier_amont)
        if amont != attendu:
            print(f"Le fichier local ne correspond pas au commit {epingle}.\n"
                  f"  amont  : {amont}\n  verrou : {attendu}", file=sys.stderr)
            return 1
    origine = (" et au contenu du commit sur GitHub" if avec_reseau
               else " ; origine non verifiee (--reseau)")
    print(f"OK: {FICHIER.relative_to(RACINE)} correspond au commit {epingle} "
          f"({taille} octets){origine}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    groupe = parseur.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--sha", help="commit complet (40 caracteres) du depot a epingler")
    groupe.add_argument("--verify", action="store_true", help="verifier le fichier present")
    groupe.add_argument("--ecart", action="store_true",
                        help="echouer si le moteur epingle n'est plus la tete de main")
    parseur.add_argument("--reseau", action="store_true",
                         help="avec --verify : recouper le contenu avec le commit epingle sur GitHub")
    parseur.add_argument("--expect",
                         help="empreinte sha256 attendue, issue de la revue independante")
    arguments = parseur.parse_args(argv)

    if arguments.verify:
        if arguments.expect is not None:
            parseur.error("--expect s'utilise avec --sha, pas avec --verify")
        return verifier(avec_reseau=arguments.reseau)
    if arguments.ecart:
        if arguments.expect is not None:
            parseur.error("--expect s'utilise avec --sha, pas avec --ecart")
        if arguments.reseau:
            parseur.error("--ecart interroge deja l'amont, --reseau est inutile")
        return ecart()
    if arguments.reseau:
        parseur.error("--reseau s'utilise avec --verify, pas avec --sha")

    # Un SHA abrege est ambigu a la resolution, et le verrou enregistrait « main » ou sept
    # caracteres : le commit epingle doit etre complet pour etre reproductible.
    sha = (arguments.sha or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        print(f"SHA de commit complet attendu (40 caracteres hexadecimaux), recu : "
              f"{arguments.sha!r}", file=sys.stderr)
        return 2

    try:
        if not sur_main(sha):
            print(f"Le commit {sha} n'est pas sur main de {DEPOT} : refusé", file=sys.stderr)
            return 1
    except (OSError, ValueError) as exc:
        print(f"Ascendance non verifiee : {exc}", file=sys.stderr)
        return 1
    donnees = telecharger(sha)
    if arguments.expect is not None:
        attendu = arguments.expect.strip().lower()
        if not re.fullmatch(r"[0-9a-f]{64}", attendu):
            print("--expect attend une empreinte sha256 de 64 caracteres hexadecimaux "
                  "(la chaine vide ne vaut pas absence de controle)", file=sys.stderr)
            return 2
        reelle = empreinte(donnees)
        if reelle != attendu:
            print(f"Empreinte inattendue pour {sha} :\n  revue : {attendu}\n  recue : {reelle}",
                  file=sys.stderr)
            return 1
    enregistrer(sha, donnees)
    print(f"OK: {len(donnees)} octets recuperes au commit {sha} "
          f"-> {FICHIER.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
