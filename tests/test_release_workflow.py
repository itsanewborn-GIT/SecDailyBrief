"""Le contrôle du tube dans le workflow de release suit le contrat courant des secrets."""
from __future__ import annotations

import json
import re
from pathlib import Path

from secdailybrief import __main__ as point_entree

RACINE = Path(__file__).resolve().parent.parent


def test_les_charges_completes_du_workflow_release_couvrent_toutes_les_cles():
    """Une clé ajoutée au tube sans la charge de release casse les deux archives."""
    workflow = (RACINE / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")

    scripts = []
    lignes = workflow.splitlines()
    i = 0
    while i < len(lignes):
        entete = re.match(r"^(\s*)run:\s*\|\s*$", lignes[i])
        if not entete:
            i += 1
            continue
        base = len(entete.group(1))
        i += 1
        bloc = []
        while i < len(lignes):
            ligne = lignes[i]
            if ligne.strip() and len(ligne) - len(ligne.lstrip(" ")) <= base:
                break
            bloc.append(ligne[base + 2:] if len(ligne) > base else "")
            i += 1
        scripts.append("\n".join(bloc))

    charges = re.findall(
        r"'(\{\"EMAIL_PASSWORD\":\"x\",[^']+\})'", "\n".join(scripts))
    assert len(charges) == 2, "une charge complète pour Windows, une pour Linux"
    for brute in charges:
        charge = json.loads(brute)
        assert tuple(charge) == point_entree._CLES_SECRETES
        assert all(isinstance(valeur, str) and valeur for valeur in charge.values())
