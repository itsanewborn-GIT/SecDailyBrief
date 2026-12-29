"""L'exception OSV expire : un test force sa revue avant l'echeance (audit r2, m-8)."""
from __future__ import annotations

import tomllib
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def test_l_exception_osv_expire_dans_la_fenetre_de_revue():
    donnees = tomllib.loads((RACINE / "osv-scanner.toml").read_text(encoding="utf-8"))
    exceptions = donnees.get("IgnoredVulns") or []
    assert exceptions, "une exception OSV expirante doit rester lisible dans le fichier"
    jours = []
    for exception in exceptions:
        echeance = exception.get("effectiveUntil")
        assert isinstance(echeance, date), "effectiveUntil doit etre une date"
        jours.append((echeance - date.today()).days)
    assert min(jours) > 0, (
        "exception OSV expiree : la retirer ou refaire la revue avant de la prolonger")
    assert max(jours) <= 45, (
        "exception OSV sans echeance proche : revoir la fenetre de rappel de 45 jours")
