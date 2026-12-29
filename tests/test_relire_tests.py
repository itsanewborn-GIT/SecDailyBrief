"""Tests du cliquet de relecture des tests : la liste accepte l'existant, refuse le nouveau."""
from __future__ import annotations

import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "relire_tests", RACINE / "tools" / "relire_tests.py")
relire = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(relire)


def test_la_liste_versionnee_couvre_tous_les_cas_signales():
    """Le cliquet ne passe que si chaque littéral signalé a sa décision écrite."""
    acceptes = relire.lire_exceptions(RACINE / "tools" / "relire_tests.exceptions.tsv")
    cles = {(fichier, litteral) for fichier, _, litteral, _, _ in relire.suspects()}

    assert cles <= set(acceptes), sorted(cles - set(acceptes))


def test_un_nouveau_litteral_fait_echouer_le_cliquet(tmp_path, monkeypatch):
    """Un test qui recopie une valeur du code sans décision doit faire échouer la CI."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "code.py").write_text('MESSAGE = "une valeur recopiee 42"\n', encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_nouveau.py").write_text(
        'def test_x():\n    assert "une valeur recopiee 42" in "x"\n', encoding="utf-8")
    exceptions = tmp_path / "exceptions.tsv"
    exceptions.write_text("# vide\n", encoding="utf-8")

    monkeypatch.setattr(relire, "SOURCE", source)
    monkeypatch.setattr(relire, "TESTS", tests)
    monkeypatch.setattr(relire, "VENDOR", tmp_path / "vendor" / "absent.py", raising=False)

    assert relire.main(["--exceptions", str(exceptions)]) == 1


def test_une_exception_perimee_est_signalee_sans_echouer(tmp_path, monkeypatch, capsys):
    """Une ligne dont le cas a disparu doit être retirée, mais ne bloque pas la CI."""
    monkeypatch.setattr(relire, "suspects", lambda: [])
    exceptions = tmp_path / "exceptions.tsv"
    exceptions.write_text("test_vieux.py\tvaleur disparue\traison\n", encoding="utf-8")

    assert relire.main(["--exceptions", str(exceptions)]) == 0
    assert "PÉRIMÉ" in capsys.readouterr().out


def test_un_litteral_recopie_du_vendeur_est_signale(tmp_path, monkeypatch):
    """m-2 (audit du 20 décembre) : le cliquet lit aussi les octets vendus."""
    source = tmp_path / "source"
    source.mkdir()
    vendeur = tmp_path / "vendor" / "veille.py"
    vendeur.parent.mkdir()
    vendeur.write_text('MESSAGE = "valeur vendue 77"\n', encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_vendeur.py").write_text(
        'def test_x():\n    assert "valeur vendue 77" in "x"\n', encoding="utf-8")
    exceptions = tmp_path / "exceptions.tsv"
    exceptions.write_text("# vide\n", encoding="utf-8")

    monkeypatch.setattr(relire, "SOURCE", source)
    monkeypatch.setattr(relire, "VENDOR", vendeur, raising=False)
    monkeypatch.setattr(relire, "TESTS", tests)

    assert relire.main(["--exceptions", str(exceptions)]) == 1


def test_un_entier_recopie_est_signale(tmp_path, monkeypatch):
    """m-2 (audit du 20 décembre) : un seuil entier recopié n'est plus invisible."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "code.py").write_text("PLAFOND = 1234567\n", encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_seuil.py").write_text(
        "from module import PLAFOND\n\n\ndef test_x():\n"
        "    assert PLAFOND == 1234567\n", encoding="utf-8")
    exceptions = tmp_path / "exceptions.tsv"
    exceptions.write_text("# vide\n", encoding="utf-8")

    monkeypatch.setattr(relire, "SOURCE", source)
    monkeypatch.setattr(relire, "VENDOR", tmp_path / "vendor" / "absent.py", raising=False)
    monkeypatch.setattr(relire, "TESTS", tests)

    assert relire.main(["--exceptions", str(exceptions)]) == 1
