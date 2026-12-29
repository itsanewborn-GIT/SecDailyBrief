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
