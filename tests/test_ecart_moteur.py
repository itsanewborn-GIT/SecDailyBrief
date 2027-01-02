"""Le garde-fou d'ecart : `--ecart` doit echouer des que le pin n'est plus la tete de main.

Ces tests restent hors ligne : la tete de l'amont et le telechargement sont remplaces.
Ce qui est verifie ici n'est pas GitHub, c'est la decision de l'outil — 0 quand le pin est la
tete, 1 dans tous les autres cas, et jamais un silence.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
EPINGLE = "a" * 40
TETE = "b" * 40


def _module():
    spec = importlib.util.spec_from_file_location(
        "fetch_engine_ecart", RACINE / "tools" / "fetch_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _isole(monkeypatch, tmp_path, contenu="def a():\n    return 1\n", commit=EPINGLE):
    fe = _module()
    monkeypatch.setattr(fe, "RACINE", tmp_path)
    monkeypatch.setattr(fe, "VENDOR", tmp_path)
    monkeypatch.setattr(fe, "FICHIER", tmp_path / "veille.py")
    monkeypatch.setattr(fe, "VERROU", tmp_path / "engine.json")
    octets = contenu.encode("utf-8")
    (tmp_path / "veille.py").write_bytes(octets)
    (tmp_path / "engine.json").write_bytes(json.dumps({
        "depot": fe.DEPOT, "commit": commit,
        "sha256": hashlib.sha256(octets).hexdigest(), "octets": len(octets),
    }).encode("utf-8"))
    return fe


def test_pin_sur_la_tete_ne_dit_rien(monkeypatch, tmp_path, capsys):
    fe = _isole(monkeypatch, tmp_path)
    monkeypatch.setattr(fe, "tete_amont", lambda: EPINGLE)

    assert fe.ecart() == 0
    assert "OK" in capsys.readouterr().out


def test_un_moteur_qui_a_bouge_fait_echouer_le_controle(monkeypatch, tmp_path, capsys):
    fe = _isole(monkeypatch, tmp_path)
    monkeypatch.setattr(fe, "tete_amont", lambda: TETE)
    monkeypatch.setattr(fe, "telecharger", lambda sha: b"def a():\n    return 1\n")

    assert fe.ecart() == 1
    erreur = capsys.readouterr().err
    assert "a bouge" in erreur
    # Le message doit donner de quoi agir, pas seulement constater.
    assert f"--sha {TETE}" in erreur


def test_l_ecart_nomme_les_fonctions_concernees(monkeypatch, tmp_path, capsys):
    local = "def a():\n    return 1\n\ndef b():\n    return 2\n"
    amont = ("def a():\n    return 99\n\ndef b():\n    return 2\n\ndef c():\n    return 3\n")
    fe = _isole(monkeypatch, tmp_path, contenu=local)
    monkeypatch.setattr(fe, "tete_amont", lambda: TETE)
    monkeypatch.setattr(fe, "telecharger", lambda sha: amont.encode("utf-8"))

    assert fe.ecart() == 1
    erreur = capsys.readouterr().err
    assert "absentes ici : 1" in erreur and "c" in erreur
    assert "differentes : 1" in erreur and "a" in erreur


def test_un_fichier_hors_verrou_est_signale_au_lieu_d_un_ecart_nul(monkeypatch, tmp_path, capsys):
    """Un fichier retouche a la main ne doit pas faire lire « 0 fonction absente »."""
    fe = _isole(monkeypatch, tmp_path)
    (tmp_path / "veille.py").write_bytes(b"def a():\n    return 42\n")
    monkeypatch.setattr(fe, "tete_amont", lambda: TETE)
    monkeypatch.setattr(fe, "telecharger", lambda sha: b"def a():\n    return 42\n")

    assert fe.ecart() == 1
    assert "ne correspond pas a l'empreinte du verrou" in capsys.readouterr().err


def test_amont_injoignable_echoue_ferme(monkeypatch, tmp_path, capsys):
    fe = _isole(monkeypatch, tmp_path)

    def _panne():
        raise OSError("reseau coupe")

    monkeypatch.setattr(fe, "tete_amont", _panne)

    assert fe.ecart() == 1
    assert "non mesurable" in capsys.readouterr().err


def test_un_verrou_illisible_echoue_ferme(monkeypatch, tmp_path, capsys):
    fe = _isole(monkeypatch, tmp_path)
    (tmp_path / "engine.json").write_bytes(b'{"commit": "main"}')

    assert fe.ecart() == 1
    assert "commit epingle invalide" in capsys.readouterr().err


def test_le_mode_ecart_est_exclusif_des_autres(monkeypatch, tmp_path):
    fe = _isole(monkeypatch, tmp_path)

    with pytest.raises(SystemExit):
        fe.main(["--ecart", "--verify"])
    with pytest.raises(SystemExit):
        fe.main(["--ecart", "--sha", EPINGLE])
