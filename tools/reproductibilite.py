"""Archives normalisées et comparaison de deux constructions.

Le travail ne repose que sur la bibliothèque standard : un ZIP ou un tar.gz écrit ici
ignore l'ordre du système de fichiers, les mtimes locaux, les propriétaires et le nom du
fichier gzip. Les scripts ``build/build.ps1`` et ``build/build.sh`` l'utilisent après
PyInstaller ; la commande ``comparer`` mesure honnêtement si deux archives sont identiques
octet pour octet **et** membre pour membre.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from collections import Counter
from pathlib import Path


def epoch_source(racine: Path, environnement: dict | None = None) -> int:
    """SOURCE_DATE_EPOCH, sinon la date du dernier commit du dépôt."""
    brut = (environnement or os.environ).get("SOURCE_DATE_EPOCH")
    if brut is not None:
        try:
            epoch = int(brut)
        except ValueError as exc:
            raise ValueError("SOURCE_DATE_EPOCH : entier Unix attendu") from exc
        if epoch < 0:
            raise ValueError("SOURCE_DATE_EPOCH doit être positif ou nul")
        return epoch
    resultat = subprocess.run(
        ["git", "-C", str(racine), "log", "-1", "--format=%ct"],
        capture_output=True, text=True, check=False)
    if resultat.returncode != 0 or not resultat.stdout.strip():
        raise ValueError("aucun SOURCE_DATE_EPOCH et date du commit introuvable")
    try:
        return int(resultat.stdout.strip())
    except ValueError as exc:
        raise ValueError("date du commit inexploitable pour SOURCE_DATE_EPOCH") from exc


def _date_zip(epoch: int) -> tuple[int, int, int, int, int, int]:
    # ZIP ne représente pas les dates antérieures à 1980 ni au-delà de 2107.
    borne = max(315532800, min(int(epoch), 4354819198))
    return time.gmtime(borne)[:6]


def _est_reparse(chemin: Path) -> bool:
    """Symlink, jonction ou autre point de réparation Windows (sans suivre le lien)."""
    if chemin.is_symlink():
        return True
    isjunction = getattr(os.path, "isjunction", None)
    if isjunction is not None and isjunction(str(chemin)):
        return True
    attributs = getattr(chemin.lstat(), "st_file_attributes", 0)
    return bool(attributs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def _membres(dossier: Path) -> list[Path]:
    """Parcours sans jamais suivre un symlink ou une jonction, trié par chemin POSIX."""
    resultats: list[Path] = []

    def visiter(parent: Path) -> None:
        with os.scandir(parent) as brut:
            entrees = sorted(brut, key=lambda e: e.name)
        for entree in entrees:
            chemin = Path(entree.path)
            # lstat/jonction AVANT de demander si c'est un dossier : rglob et is_dir()
            # suivent une jonction Windows et aspireraient les fichiers hors de l'arbre.
            if entree.is_symlink() or _est_reparse(chemin):
                resultats.append(chemin)
                continue
            if entree.is_dir(follow_symlinks=False):
                resultats.append(chemin)
                visiter(chemin)
            elif entree.is_file(follow_symlinks=False):
                resultats.append(chemin)
            else:
                raise ValueError(f"type de fichier refusé dans l'archive : {chemin}")

    visiter(dossier)
    return sorted(resultats, key=lambda p: p.relative_to(dossier).as_posix())


def _temporaire(archive: Path) -> Path:
    """Fichier neuf exclusif et imprévisible dans le dossier de destination."""
    descripteur, nom = tempfile.mkstemp(
        prefix=f".{archive.name}.", suffix=".tmp", dir=archive.parent)
    os.close(descripteur)
    return Path(nom)


def _remplacer(tmp: Path, destination: Path) -> None:
    try:
        os.replace(tmp, destination)
    except OSError:
        tmp.unlink(missing_ok=True)
        raise


def ecrire_zip(dossier: Path, archive: Path, epoch: int | None = None) -> None:
    """Écrit les contenus du dossier (relatifs à sa racine) dans un ZIP déterministe."""
    dossier = Path(dossier).resolve()
    archive = Path(archive)
    if not dossier.is_dir():
        raise ValueError(f"dossier introuvable : {dossier}")
    if epoch is None:
        epoch = epoch_source(Path.cwd())
    date = _date_zip(epoch)
    archive.parent.mkdir(parents=True, exist_ok=True)
    membres = _membres(dossier)
    for chemin in membres:
        if _est_reparse(chemin):
            raise ValueError(f"lien refusé pour un ZIP : {chemin}")
    tmp = _temporaire(archive)
    try:
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as sortie:
            for chemin in membres:
                relatif = chemin.relative_to(dossier).as_posix()
                if chemin.is_dir():
                    info = zipfile.ZipInfo(relatif + "/", date_time=date)
                    info.create_system = 3
                    info.external_attr = (stat.S_IFDIR | 0o755) << 16 | 0x10
                    sortie.writestr(info, b"")
                    continue
                info = zipfile.ZipInfo(relatif, date_time=date)
                info.create_system = 3
                mode = stat.S_IFREG | (0o755 if chemin.stat().st_mode & 0o111 else 0o644)
                info.external_attr = mode << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                sortie.writestr(info, chemin.read_bytes())
        _remplacer(tmp, archive)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def ecrire_tar(dossier: Path, archive: Path, epoch: int | None = None,
               nom_racine: str | None = None) -> None:
    """Écrit un tar.gz normalisé, avec le dossier racine demandé dans l'archive."""
    dossier = Path(dossier).resolve()
    archive = Path(archive)
    if not dossier.is_dir():
        raise ValueError(f"dossier introuvable : {dossier}")
    if epoch is None:
        epoch = epoch_source(Path.cwd())
    racine = nom_racine or dossier.name
    if "/" in racine or "\\" in racine or racine in ("", ".", ".."):
        raise ValueError("nom de racine d'archive invalide")
    archive.parent.mkdir(parents=True, exist_ok=True)
    tmp = _temporaire(archive)
    try:
        with tmp.open("wb") as brut:
            with gzip.GzipFile(filename="", mode="wb", fileobj=brut, mtime=epoch,
                               compresslevel=9) as gz:
                with tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as sortie:
                    racine_info = sortie.gettarinfo(str(dossier), arcname=racine)
                    racine_info.uid = racine_info.gid = 0
                    racine_info.uname = racine_info.gname = ""
                    racine_info.mtime = epoch
                    racine_info.mode = 0o755
                    sortie.addfile(racine_info)
                    for chemin in _membres(dossier):
                        relatif = chemin.relative_to(dossier).as_posix()
                        arcname = f"{racine}/{relatif}"
                        info = sortie.gettarinfo(str(chemin), arcname=arcname)
                        info.uid = info.gid = 0
                        info.uname = info.gname = ""
                        info.mtime = epoch
                        if chemin.is_symlink():
                            cible = os.readlink(chemin)
                            if (not cible or os.path.isabs(cible)
                                    or any(c in cible for c in "\r\n\0")):
                                raise ValueError(f"lien symbolique hors arbre : {chemin}")
                            try:
                                resolue = (chemin.parent / cible).resolve(strict=False)
                            except (OSError, RuntimeError) as exc:
                                raise ValueError(
                                    f"lien symbolique illisible ou bouclé : {chemin}") from exc
                            if resolue != dossier and dossier not in resolue.parents:
                                raise ValueError(f"lien symbolique hors arbre : {chemin}")
                            info.mode = 0o777
                            info.linkname = cible
                            sortie.addfile(info)
                        elif _est_reparse(chemin):
                            raise ValueError(f"jonction refusée dans l'archive : {chemin}")
                        elif chemin.is_dir():
                            info.mode = 0o755
                            sortie.addfile(info)
                        elif chemin.is_file():
                            info.mode = 0o755 if chemin.stat().st_mode & 0o111 else 0o644
                            with chemin.open("rb") as flux:
                                sortie.addfile(info, flux)
                        else:
                            raise ValueError(f"type de fichier refusé dans l'archive : {chemin}")
        _remplacer(tmp, archive)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def _sha256(flux) -> str:
    return hashlib.file_digest(flux, "sha256").hexdigest()


def empreinte_archive(archive: Path) -> dict:
    """SHA-256 du fichier et empreinte ordonnée de chaque membre."""
    archive = Path(archive)
    with archive.open("rb") as flux:
        total = _sha256(flux)
    membres = []
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as contenu:
            for info in contenu.infolist():
                digest = (None if info.is_dir()
                          else _sha256(contenu.open(info, "r")))
                membres.append({"nom": info.filename, "octets": info.file_size,
                                "sha256": digest})
    else:
        with tarfile.open(archive, "r:*") as contenu:
            for membre in contenu.getmembers():
                flux = contenu.extractfile(membre) if membre.isfile() else None
                digest = _sha256(flux) if flux is not None else None
                membres.append({"nom": membre.name, "octets": membre.size,
                                "sha256": digest})
    return {"chemin": str(archive), "octets": archive.stat().st_size,
            "sha256": total, "membres": membres}


def comparer(a: Path, b: Path) -> dict:
    """Comparaison lisible : le hash global, puis chaque membre dans l'ordre."""
    empreintes = [empreinte_archive(Path(a)), empreinte_archive(Path(b))]
    signatures = [
        Counter((m["nom"], m["octets"], m["sha256"]) for m in empreinte["membres"])
        for empreinte in empreintes
    ]
    differences = []
    for cote in (signatures[0] - signatures[1], signatures[1] - signatures[0]):
        for (nom, _, _), nombre in cote.items():
            differences.extend([nom] * nombre)
    differences = sorted(set(differences))
    return {
        "a": {cle: empreintes[0][cle] for cle in ("chemin", "octets", "sha256")},
        "b": {cle: empreintes[1][cle] for cle in ("chemin", "octets", "sha256")},
        "identiques_octet_pour_octet": empreintes[0]["sha256"] == empreintes[1]["sha256"],
        "membres_identiques": empreintes[0]["membres"] == empreintes[1]["membres"],
        "membres": {"a": len(empreintes[0]["membres"]), "b": len(empreintes[1]["membres"])},
        "differences": differences[:50],
    }


def main(arguments: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    sous = parseur.add_subparsers(dest="commande", required=True)
    for nom in ("zip", "tar"):
        commande = sous.add_parser(nom)
        commande.add_argument("dossier", type=Path)
        commande.add_argument("archive", type=Path)
        commande.add_argument("--epoch", type=int)
        if nom == "tar":
            commande.add_argument("--nom-racine")
    comparaison = sous.add_parser("comparer")
    comparaison.add_argument("a", type=Path)
    comparaison.add_argument("b", type=Path)
    options = parseur.parse_args(arguments)
    if options.commande == "zip":
        ecrire_zip(options.dossier, options.archive, options.epoch)
        return 0
    if options.commande == "tar":
        ecrire_tar(options.dossier, options.archive, options.epoch, options.nom_racine)
        return 0
    resultat = comparer(options.a, options.b)
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    return 0 if resultat["identiques_octet_pour_octet"] else 1


if __name__ == "__main__":
    sys.exit(main())
