"""Archives normalisées : deux constructions du même contenu doivent être comparables."""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from tools import reproductibilite as repro  # noqa: E402


def _arbre(tmp_path):
    dossier = tmp_path / "paquet"
    (dossier / "sous").mkdir(parents=True)
    (dossier / "b.txt").write_text("beta", encoding="utf-8")
    (dossier / "a.txt").write_text("alpha", encoding="utf-8")
    (dossier / "sous" / "c.txt").write_text("gamma", encoding="utf-8")
    for i, chemin in enumerate(sorted(dossier.rglob("*"))):
        if chemin.is_file():
            horodatage = 1_700_000_000 + i
            os.utime(chemin, (horodatage, horodatage))
    return dossier


def test_zip_deterministe_ignore_les_mtimes_et_l_ordre_de_creation(tmp_path):
    dossier = _arbre(tmp_path)
    epoch = 1_735_000_000
    premier = tmp_path / "un.zip"
    second = tmp_path / "deux.zip"
    repro.ecrire_zip(dossier, premier, epoch)

    # Même contenu, mtimes et ordre de parcours différents : l'archive ne doit pas bouger.
    for i, chemin in enumerate(reversed(sorted(dossier.rglob("*")))):
        if chemin.is_file():
            os.utime(chemin, (1_800_000_000 + i, 1_800_000_000 + i))
    repro.ecrire_zip(dossier, second, epoch)

    assert premier.read_bytes() == second.read_bytes()
    with zipfile.ZipFile(premier) as archive:
        infos = archive.infolist()
        assert [i.filename for i in infos] == [
            "a.txt", "b.txt", "sous/", "sous/c.txt"]
        assert all(i.date_time == time.gmtime(epoch)[:6] for i in infos)
        assert all(i.create_system == 3 for i in infos)
        assert all((i.external_attr >> 16) & 0o100644 == 0o100644
                   for i in infos if not i.is_dir())
        assert archive.read("a.txt") == b"alpha"


def test_tar_gz_deterministe_avec_proprietaires_et_dates_fixes(tmp_path):
    dossier = _arbre(tmp_path)
    epoch = 1_735_000_000
    premier = tmp_path / "un.tar.gz"
    second = tmp_path / "deux.tar.gz"
    repro.ecrire_tar(dossier, premier, epoch, "paquet")
    for i, chemin in enumerate(sorted(dossier.rglob("*"))):
        if chemin.is_file():
            os.utime(chemin, (1_900_000_000 + i, 1_900_000_000 + i))
    repro.ecrire_tar(dossier, second, epoch, "paquet")

    assert premier.read_bytes() == second.read_bytes()
    assert int.from_bytes(premier.read_bytes()[4:8], "little") == epoch
    with tarfile.open(premier, "r:gz") as archive:
        membres = archive.getmembers()
        assert [m.name for m in membres] == [
            "paquet", "paquet/a.txt", "paquet/b.txt", "paquet/sous", "paquet/sous/c.txt"]
        assert all(m.uid == 0 and m.gid == 0 for m in membres)
        assert all(m.uname == "" and m.gname == "" for m in membres)
        assert all(m.mtime == epoch for m in membres)
        assert all(m.mode == 0o755 for m in membres if m.isdir())
        assert all(m.mode == 0o644 for m in membres if m.isfile())
        assert archive.extractfile("paquet/sous/c.txt").read() == b"gamma"


def test_tar_conserve_les_liens_symboliques_internes_et_refuse_l_exterieur(tmp_path):
    dossier = _arbre(tmp_path)
    try:
        (dossier / "sous" / "lien-vers-a").symlink_to("../a.txt")
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"création de symlink indisponible : {exc}")
    archive = tmp_path / "liens.tar.gz"

    repro.ecrire_tar(dossier, archive, 1_735_000_000)

    with tarfile.open(archive, "r:gz") as contenu:
        lien = contenu.getmember("paquet/sous/lien-vers-a")
        assert lien.issym() and lien.linkname == "../a.txt"
        assert contenu.extractfile("paquet/a.txt").read() == b"alpha"
    (dossier / "dehors").symlink_to("../victime.txt")
    (tmp_path / "victime.txt").write_text("secret", encoding="utf-8")
    with pytest.raises(ValueError, match="hors arbre"):
        repro.ecrire_tar(dossier, tmp_path / "interdit.tar.gz", 1_735_000_000)
    with pytest.raises(ValueError, match="lien refusé"):
        repro.ecrire_zip(dossier, tmp_path / "interdit.zip", 1_735_000_000)


@pytest.mark.skipif(sys.platform != "win32", reason="jonction NTFS propre à Windows")
def test_une_jonction_windows_est_refusee_avant_de_descendre(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("alpha", encoding="utf-8")
    dehors = tmp_path / "dehors"
    dehors.mkdir()
    (dehors / "secret.txt").write_text("SECRET-OUTSIDE", encoding="utf-8")
    jonction = source / "jonction"
    resultat = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(jonction), str(dehors)],
        capture_output=True, check=False)
    if resultat.returncode != 0:
        pytest.skip(f"jonction NTFS indisponible : {resultat.stderr!r}")
    try:
        with pytest.raises(ValueError):
            repro.ecrire_zip(source, tmp_path / "zip.zip", 1_735_000_000)
        with pytest.raises(ValueError):
            repro.ecrire_tar(source, tmp_path / "tar.tar.gz", 1_735_000_000)
        assert not (tmp_path / "zip.zip").exists()
    finally:
        os.rmdir(jonction)


def test_un_temporaire_previsible_ne_detourne_pas_l_ecriture(tmp_path):
    dossier = _arbre(tmp_path)
    victime = tmp_path / "victime.txt"
    victime.write_bytes(b"important")
    piege = tmp_path / ".sortie.zip.tmp"
    try:
        os.link(victime, piege)
    except OSError as exc:
        pytest.skip(f"lien physique indisponible : {exc}")

    repro.ecrire_zip(dossier, tmp_path / "sortie.zip", 1_735_000_000)

    assert victime.read_bytes() == b"important"
    assert piege.read_bytes() == b"important"
    assert not (tmp_path / "sortie.zip").samefile(victime)


def test_le_comparateur_ne_perd_pas_les_noms_dupliques(tmp_path):
    un = tmp_path / "un.zip"
    deux = tmp_path / "deux.zip"
    with zipfile.ZipFile(un, "w") as archive:
        archive.writestr("x.txt", "alpha")
        with pytest.warns(UserWarning, match="Duplicate name"):
            archive.writestr("x.txt", "beta")
    with zipfile.ZipFile(deux, "w") as archive:
        archive.writestr("x.txt", "beta")

    resultat = repro.comparer(un, deux)

    assert not resultat["identiques_octet_pour_octet"]
    assert not resultat["membres_identiques"]
    assert resultat["membres"] == {"a": 2, "b": 1}
    assert resultat["differences"] == ["x.txt"]


def test_comparer_distingue_un_membre_change_et_confirme_l_identite(tmp_path):
    dossier = _arbre(tmp_path)
    epoch = 1_735_000_000
    un = tmp_path / "un.zip"
    deux = tmp_path / "deux.zip"
    repro.ecrire_zip(dossier, un, epoch)
    repro.ecrire_zip(dossier, deux, epoch)

    identique = repro.comparer(un, deux)
    assert identique["identiques_octet_pour_octet"]
    assert identique["membres_identiques"] and identique["differences"] == []
    assert identique["membres"] == {"a": 4, "b": 4}

    (dossier / "a.txt").write_text("ALPHA", encoding="utf-8")
    repro.ecrire_zip(dossier, deux, epoch)
    different = repro.comparer(un, deux)
    assert not different["identiques_octet_pour_octet"]
    assert not different["membres_identiques"]
    assert different["differences"] == ["a.txt"]


def test_la_commande_comparer_rend_zero_pour_identique_et_un_pour_different(
        tmp_path, capsys):
    dossier = _arbre(tmp_path)
    un = tmp_path / "un.zip"
    deux = tmp_path / "deux.zip"
    repro.ecrire_zip(dossier, un, 1_735_000_000)
    repro.ecrire_zip(dossier, deux, 1_735_000_000)
    assert repro.main(["comparer", str(un), str(deux)]) == 0
    assert '"identiques_octet_pour_octet": true' in capsys.readouterr().out
    (dossier / "b.txt").write_text("changé", encoding="utf-8")
    repro.ecrire_zip(dossier, deux, 1_735_000_000)
    assert repro.main(["comparer", str(un), str(deux)]) == 1


def test_epoch_source_lit_l_environnement_et_refuse_une_valeur_fausse():
    assert repro.epoch_source(Path("."), {"SOURCE_DATE_EPOCH": "1234"}) == 1234
    with pytest.raises(ValueError, match="SOURCE_DATE_EPOCH"):
        repro.epoch_source(Path("."), {"SOURCE_DATE_EPOCH": "demain"})
    with pytest.raises(ValueError, match="SOURCE_DATE_EPOCH"):
        repro.epoch_source(Path("."), {"SOURCE_DATE_EPOCH": "-1"})
    assert repro._date_zip(0) == (1980, 1, 1, 0, 0, 0)
    assert repro._date_zip(10**12) == (2107, 12, 31, 23, 59, 58)


def test_empreinte_archive_rend_le_hash_global_et_les_membres(tmp_path):
    dossier = _arbre(tmp_path)
    archive = tmp_path / "paquet.zip"
    repro.ecrire_zip(dossier, archive, 1_735_000_000)
    empreinte = repro.empreinte_archive(archive)
    with archive.open("rb") as flux:
        assert empreinte["sha256"] == hashlib.file_digest(flux, "sha256").hexdigest()
    par_nom = {m["nom"]: m for m in empreinte["membres"]}
    assert par_nom["a.txt"]["sha256"] == hashlib.sha256(b"alpha").hexdigest()
    assert par_nom["sous/"]["sha256"] is None


def test_les_deux_scripts_de_construction_emploient_le_helper_normalise():
    racine = Path(__file__).resolve().parents[1]
    powershell = (racine / "build" / "build.ps1").read_text(encoding="utf-8")
    shell = (racine / "build" / "build.sh").read_text(encoding="utf-8")
    assert "SOURCE_DATE_EPOCH" in powershell and "SOURCE_DATE_EPOCH" in shell
    assert r"tools\reproductibilite.py zip" in powershell
    assert "tools/reproductibilite.py tar" in shell
    assert "Compress-Archive -Path" not in powershell
    assert "tar -C" not in shell
