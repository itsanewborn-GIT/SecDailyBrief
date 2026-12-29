"""Envoi d'un message de test sur un canal de discussion, sans toucher a l'etat."""
from __future__ import annotations

import json
import urllib.error
import urllib.request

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


def envoyer_test(canal: str, jetons: dict[str, str], reglages: dict | None = None,
                 *, timeout: float = 10.0) -> str:
    """Envoie le message de test et leve ValueError si le service refuse.

    Aucun fichier d'etat, historique ou compteur de livraisons n'est touche : seul le
    message explicite part sur le canal choisi.
    """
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
