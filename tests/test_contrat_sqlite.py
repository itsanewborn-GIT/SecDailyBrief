"""Contrat SQLite de bout en bout : le moteur epingle cree, l'application relit."""
from __future__ import annotations

import hashlib
import sqlite3
from datetime import date, datetime, timedelta, timezone

from secdailybrief import engine, tendances


def test_le_moteur_epingle_cree_la_base_et_tendances_la_relit_sans_ecrire(
        tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # Le même chargeur que tendances : octets vérifiés de vendor/veille.py.
    veille = engine.module(tmp_path)
    conn = veille.open_db()
    assert conn is not None
    jour = date(2026, 12, 27)
    # Le moteur ignore les trois premiers jours d'amorcage : quatre jours sont necessaires.
    for decalage in (1, 2, 3, 4):
        veille.store_stats(
            conn,
            {"Alertes": [veille.Article(
                source="Flux contractuel", title="Article de contrat",
                link=f"https://example.test/contrat-{decalage}",
                date=datetime(2026, 12, 26, 12, tzinfo=timezone.utc), score=15,
                severity="🔴", category="Alertes")]},
            {}, (jour - timedelta(days=decalage)).isoformat(),
        )
    assert veille.record_source_runs(
        conn, [veille.SourceOutcome("Flux contractuel", "ok", tentatives=1, articles=1)],
        run_id="2026-12-26T05:00:00+00:00", mode="run") == 1
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 4
    conn.close()

    base = tmp_path / "stats.db"
    avant = hashlib.sha256(base.read_bytes()).hexdigest()
    resultat = tendances.charger(tmp_path, aujourd_hui=jour)
    assert resultat is not None
    assert resultat["statistiques"]
    assert resultat["serie"][-1] == {"date": "2026-12-26", "articles": 1, "critiques": 1}
    assert hashlib.sha256(base.read_bytes()).hexdigest() == avant
    lecture = sqlite3.connect(base.as_uri() + "?mode=ro", uri=True)
    try:
        assert lecture.execute("SELECT COUNT(*) FROM source_runs").fetchone()[0] == 1
        assert lecture.execute("SELECT etat, articles FROM source_runs").fetchone() == ("ok", 1)
    finally:
        lecture.close()
