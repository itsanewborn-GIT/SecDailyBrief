"""Envoi d'un message de test sur un canal de discussion, sans toucher a l'etat."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone

import requests

from . import config as configuration

MESSAGE_TEST = "🧪 SecDailyBrief — TEST DE CANAL. Ceci n'est pas une alerte."


def _requete(canal: str, jetons: dict[str, str], reglages: dict | None = None) -> tuple[str, dict]:
    """Construit la requete du canal avec les memes regles d'adresse que les alertes."""
    if canal in ("slack", "discord"):
        url = str(jetons.get(f"{canal}_webhook") or "").strip()
        if not configuration._webhook_utilisable(url, reglages):  # noqa: SLF001
            raise ValueError("adresse du webhook absente ou invalide")
        if canal == "slack":
            texte = MESSAGE_TEST.replace("@", "@\u200b")
            return url, {"text": texte}
        return url, {"content": MESSAGE_TEST, "allowed_mentions": {"parse": []}}
    if canal == "telegram":
        token = str(jetons.get("telegram_token") or "").strip()
        chat = str(jetons.get("telegram_chat") or "").strip()
        if ":" not in token or len(token) < 20 or not chat:
            raise ValueError("jeton ou identifiant de conversation Telegram invalide")
        return f"https://api.telegram.org/bot{token}/sendMessage", {
            "chat_id": chat, "text": MESSAGE_TEST}
    raise ValueError("canal inconnu")


def _envoyer_test_bluesky(jetons: dict[str, str], *, timeout: float = 10.0) -> str:
    """Message de test via AT Protocol : session, puis creation d'un post explicite."""
    identifiant = str(jetons.get("bluesky_identifier") or "").strip()
    motdepasse = str(jetons.get("bluesky_app_password") or "").strip()
    if not configuration.bluesky_valide(identifiant, motdepasse):
        raise ValueError("identifiant ou mot de passe d'application Bluesky invalide")
    if identifiant.startswith("@"):
        identifiant = identifiant[1:]
    pds = "https://bsky.social"
    try:
        reponse = requests.post(
            pds + "/xrpc/com.atproto.server.createSession",
            json={"identifier": identifiant, "password": motdepasse},
            timeout=timeout, allow_redirects=False)
    except requests.RequestException as exc:
        raise ValueError("service injoignable") from exc
    try:
        code = int(reponse.status_code)
        corps = reponse.content
    finally:
        reponse.close()
    if code != 200:
        raise ValueError(f"Bluesky a refuse la session (HTTP {code})")
    try:
        session = json.loads(corps.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("reponse Bluesky illisible") from exc
    did = session.get("did") if isinstance(session, dict) else None
    jeton = session.get("accessJwt") if isinstance(session, dict) else None
    if not isinstance(did, str) or not did.startswith("did:") or not isinstance(jeton, str):
        raise ValueError("session Bluesky incomplete")
    charge = {
        "repo": did,
        "collection": "app.bsky.feed.post",
        "validate": True,
        "record": {
            "$type": "app.bsky.feed.post",
            "text": MESSAGE_TEST,
            "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "langs": ["fr"],
        },
    }
    try:
        reponse = requests.post(
            pds + "/xrpc/com.atproto.repo.createRecord",
            json=charge,
            headers={"Authorization": f"Bearer {jeton}", "Content-Type": "application/json",
                     "Accept": "application/json"},
            timeout=timeout, allow_redirects=False)
    except requests.RequestException as exc:
        raise ValueError("service injoignable") from exc
    try:
        code = int(reponse.status_code)
    finally:
        reponse.close()
    if not 200 <= code < 300:
        raise ValueError(f"Bluesky a refuse le message de test (HTTP {code})")
    return "Message de test accepté par le service."


def envoyer_test(canal: str, jetons: dict[str, str], reglages: dict | None = None,
                 *, timeout: float = 10.0) -> str:
    """Envoie le message de test et leve ValueError si le service refuse.

    Aucun fichier d'etat, historique ou compteur de livraisons n'est touche : seul le
    message explicite part sur le canal choisi.
    """
    if canal == "bluesky":
        return _envoyer_test_bluesky(jetons, timeout=timeout)
    url, charge = _requete(canal, jetons, reglages)
    requete = urllib.request.Request(
        url, data=json.dumps(charge, ensure_ascii=False).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "SecDailyBrief"})
    try:
        with urllib.request.urlopen(requete, timeout=timeout) as reponse:  # noqa: S310
            if not 200 <= int(reponse.status) < 300:
                raise ValueError(f"HTTP {reponse.status}")
    except urllib.error.HTTPError as exc:
        raise ValueError(f"HTTP {exc.code}") from exc
    except (urllib.error.URLError, OSError) as exc:
        raise ValueError("service injoignable") from exc
    return "Message de test accepté par le service."
