"""Les boutons de test n'envoient qu'un message explicite et ne touchent aucun etat."""
from __future__ import annotations

import json

import pytest

from secdailybrief import canaux_test
from secdailybrief import config as configuration


class _Reponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


@pytest.mark.parametrize("canal,jetons,attendu", [
    ("slack", {"slack_webhook": "https://hooks.slack.com/services/T/B/X"}, "text"),
    ("discord", {"discord_webhook": "https://discord.com/api/webhooks/1/x"}, "content"),
    ("telegram", {"telegram_token": "123456:abcdefghijklmnopqrstuvwxyz",
                  "telegram_chat": "-100999"}, "text"),
])
def test_message_de_test_envoye_sans_etat(monkeypatch, tmp_path, canal, jetons, attendu):
    vus = []

    def faux_urlopen(requete, timeout):
        vus.append((requete, json.loads(requete.data.decode("utf-8"))))
        return _Reponse()

    monkeypatch.setattr(canaux_test.urllib.request, "urlopen", faux_urlopen)
    monkeypatch.chdir(tmp_path)
    assert "accepté" in canaux_test.envoyer_test(canal, jetons, {})
    requete, charge = vus[0]
    assert "TEST DE CANAL" in charge[attendu]
    assert requete.full_url.startswith("https://")
    assert list(tmp_path.iterdir()) == []


def test_adresses_invalides_ne_sont_jamais_appelees(monkeypatch):
    def interdit(*args, **kwargs):
        raise AssertionError("aucun appel reseau ne doit partir")

    monkeypatch.setattr(canaux_test.urllib.request, "urlopen", interdit)
    for canal, jetons in (("slack", {"slack_webhook": "http://exemple.test/x"}),
                           ("discord", {"discord_webhook": ""}),
                           ("telegram", {"telegram_token": "court", "telegram_chat": "1"})):
        with pytest.raises(ValueError):
            canaux_test.envoyer_test(canal, jetons, {})


def test_http_de_test_refuse_par_defaut_mais_accepte_si_consenti():
    jetons = {"slack_webhook": "http://127.0.0.1:8080/x"}
    with pytest.raises(ValueError):
        canaux_test._requete("slack", jetons, {})
    assert canaux_test._requete("slack", jetons, {"webhooks_http": True})[0].startswith("http:")
    assert configuration._webhook_utilisable(jetons["slack_webhook"], {"webhooks_http": True})


class _ReponseBluesky:
    def __init__(self, status: int, charge):
        self.status_code = status
        self.content = json.dumps(charge).encode("utf-8")
        self.ferme = False

    def close(self):
        self.ferme = True


def test_le_message_de_test_bluesky_cree_une_session_puis_un_post(monkeypatch, tmp_path):
    appels = []

    def faux_post(url, **options):
        appels.append((url, options))
        if url.endswith("createSession"):
            return _ReponseBluesky(200, {"did": "did:plc:test", "accessJwt": "jeton"})
        assert url.endswith("createRecord")
        return _ReponseBluesky(200, {"uri": "at://did:plc:test/app.bsky.feed.post/x",
                                     "cid": "bafy"})

    monkeypatch.setattr(canaux_test.requests, "post", faux_post)
    monkeypatch.chdir(tmp_path)
    assert "accepté" in canaux_test.envoyer_test(
        "bluesky", {"bluesky_identifier": "@compte.example",
                    "bluesky_app_password": "abcd-efgh-ijkl-mnop"}, {})
    assert appels[0][0].endswith("/com.atproto.server.createSession")
    assert appels[1][0].endswith("/com.atproto.repo.createRecord")
    assert appels[0][1]["json"]["identifier"] == "compte.example"
    assert appels[0][1]["json"]["password"] == "abcd-efgh-ijkl-mnop"
    record = appels[1][1]["json"]["record"]
    assert "TEST DE CANAL" in record["text"]
    assert appels[1][1]["json"]["repo"] == "did:plc:test"
    assert appels[1][1]["headers"]["Authorization"] == "Bearer jeton"
    assert list(tmp_path.iterdir()) == []


def test_un_identifiant_bluesky_invalide_n_appelle_pas_le_reseau(monkeypatch):
    def interdit(*args, **kwargs):  # pragma: no cover
        raise AssertionError("aucun appel reseau ne doit partir")

    monkeypatch.setattr(canaux_test.requests, "post", interdit)
    for jetons in (
            {"bluesky_identifier": "", "bluesky_app_password": "abcd-efgh"},
            {"bluesky_identifier": "@x.bsky.social", "bluesky_app_password": ""},
            {"bluesky_identifier": "pas un identifiant", "bluesky_app_password": "abcd-efgh"}):
        with pytest.raises(ValueError):
            canaux_test.envoyer_test("bluesky", jetons, {})
