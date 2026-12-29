"""Audit local v2 : préparation d'un diff figé et validation stricte des rapports."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from tools import audit_local_v2 as audit


def _git(repo: Path, *args: str) -> str:
    resultat = subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        text=True,
        encoding="utf-8",
    )
    return resultat.stdout.strip()


def _depot(tmp_path: Path) -> tuple[Path, str, str]:
    repo = tmp_path / "depot"
    repo.mkdir()
    _git(repo, "init", "-q")
    (repo / "README.md").write_text("base\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "README.md").write_text("base\najout\n", encoding="utf-8")
    (repo / "autre.txt").write_text("fichier ajouté\n", encoding="utf-8")
    _git(repo, "add", "README.md", "autre.txt")
    _git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "commit", "-q", "-m", "tête")
    tete = _git(repo, "rev-parse", "HEAD")
    return repo, base, tete


def _constat(identifiant: str = "SEC-01", **remplacements: str) -> dict[str, str]:
    constat = {
        "id": identifiant,
        "category": "security",
        "claim_type": "hardening",
        "severity": "minor",
        "confidence": "high",
        "file": "README.md",
        "line": "2",
        "title": "Durcissement à vérifier",
        "evidence": "ajout",
        "entry_point": "Lecture du fichier par le lead.",
        "attack_path": "Aucun chemin d'attaque démontré ; simple durcissement.",
        "preconditions": "Aucune.",
        "new_capability": "Aucune capacité nouvelle n'est démontrée.",
        "existing_equivalent": "Le texte ajouté est déjà autorisé par le README.",
        "test_proposal": "Aucun test rouge proposé pour un durcissement non exploitable.",
        "recommendation": "Conserver la règle explicite.",
    }
    constat.update(remplacements)
    return constat


def _ecrire_rapports(run_dir: Path, tete: str, constats: dict[str, list[dict]] | None = None):
    round1 = run_dir / "round1"
    round1.mkdir()
    for role in audit.ROLES:
        rapport = {
            "role": role,
            "reviewed_revision": tete,
            "findings": (constats or {}).get(role, []),
            "not_reviewed": ["Historique Git hors du diff."],
        }
        (round1 / f"{role}.json").write_text(json.dumps(rapport), encoding="utf-8")


def test_preparer_fige_le_diff_et_refuse_d_ecraser_un_run(tmp_path: Path):
    repo, base, tete = _depot(tmp_path)
    run_dir = audit.preparer(repo, base[:8], tete[:8], "run-test", tmp_path / "runs")
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert run["schema"] == audit.SCHEMA_RUN
    assert run["base"] == base
    assert run["tete"] == tete
    assert run["fichiers_modifies"] == ["README.md", "autre.txt"]
    diff = (run_dir / "diff.patch").read_bytes()
    assert hashlib.sha256(diff).hexdigest() == run["diff_sha256"]
    assert b"+ajout" in diff

    with pytest.raises(audit.AuditLocalError, match="existe déjà"):
        audit.preparer(repo, base, tete, "run-test", tmp_path / "runs")


def test_valider_accepte_quatre_rapports_conformes(tmp_path: Path):
    repo, base, tete = _depot(tmp_path)
    run_dir = audit.preparer(repo, base, tete, "run-valide", tmp_path / "runs")
    _ecrire_rapports(run_dir, tete, {"securite": [_constat()]})

    valide, erreurs, sortie = audit.valider(run_dir)

    assert valide and erreurs == []
    assert sortie["constats_par_role"] == {
        "securite": 1, "logique": 0, "qualite": 0, "adversaire": 0,
    }
    assert json.loads((run_dir / "validation.json").read_text(encoding="utf-8"))["valide"]


def test_valider_refuse_une_evidence_non_verbatim_ou_multi_plages(tmp_path: Path):
    repo, base, tete = _depot(tmp_path)
    run_dir = audit.preparer(repo, base, tete, "run-evidence", tmp_path / "runs")
    _ecrire_rapports(run_dir, tete)
    rapport = {
        "role": "securite",
        "reviewed_revision": tete,
        "findings": [],
        "not_reviewed": ["Historique Git hors du diff."],
    }
    mauvaises = [
        "README.md:2 « ajout »",
        "base\n...\najout",
        "base\n\najout",
        "README.md:2 « ajout » ; autre.txt:1 « fichier ajouté »",
    ]
    for evidence in mauvaises:
        rapport["findings"] = [_constat(evidence=evidence)]
        (run_dir / "round1" / "securite.json").write_text(
            json.dumps(rapport), encoding="utf-8"
        )
        valide, erreurs, _ = audit.valider(run_dir)
        assert not valide
        assert any("evidence n'est pas un extrait exact" in erreur for erreur in erreurs)

    rapport["findings"] = [_constat()]
    (run_dir / "round1" / "securite.json").write_text(
        json.dumps(rapport), encoding="utf-8"
    )
    valide, erreurs, _ = audit.valider(run_dir)
    assert valide and erreurs == []


def test_valider_refuse_categorie_revision_et_fichier_non_suivi(tmp_path: Path):
    repo, base, tete = _depot(tmp_path)
    run_dir = audit.preparer(repo, base, tete, "run-invalide", tmp_path / "runs")
    mauvais = _constat(
        category="deployment_backfill",
        file="site/generated.html",
    )
    mauvais_type = _constat("LOG-01", category=["security"])
    identifiant_court = _constat("A")
    mauvais_prefixe = _constat("LOG-02")
    _ecrire_rapports(run_dir, tete, {
        "securite": [mauvais],
        "logique": [mauvais_type],
        "qualite": [identifiant_court, mauvais_prefixe],
        "adversaire": [_constat("ADV-01")],
    })
    securite = run_dir / "round1" / "securite.json"
    rapport = json.loads(securite.read_text(encoding="utf-8"))
    rapport["reviewed_revision"] = "0000000"
    securite.write_text(json.dumps(rapport), encoding="utf-8")
    valide_court, erreurs_court, _ = audit.valider(run_dir)
    assert not valide_court
    assert any("SHA hexadécimal complet" in erreur for erreur in erreurs_court)
    rapport["reviewed_revision"] = "0" * len(tete)
    securite.write_text(json.dumps(rapport), encoding="utf-8")
    adversaire = run_dir / "round1" / "adversaire.json"
    texte_adversaire = adversaire.read_text(encoding="utf-8")
    adversaire.write_text(
        texte_adversaire.replace(
            '"category": "security"', '"category": "bogus", "category": "security"', 1
        ),
        encoding="utf-8",
    )

    valide, erreurs, _ = audit.valider(run_dir)
    texte = "\n".join(erreurs)
    assert not valide
    assert "category hors contrat" in texte
    assert "category hors contrat : ['security']" in texte
    assert "id trop court" in texte
    assert "id doit commencer par QUA-" in texte
    assert "clé JSON en double : category" in texte
    assert "fichier non suivi au commit cible" in texte
    assert "reviewed_revision ne correspond pas" in texte

    (run_dir / "diff.patch").write_text("diff totalement différent", encoding="utf-8")
    with pytest.raises(audit.AuditLocalError, match="diff.patch a été modifié"):
        audit.valider(run_dir)
