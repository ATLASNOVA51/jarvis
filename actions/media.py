"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

from __future__ import annotations

import os
import subprocess
import urllib.parse
import webbrowser

from actions.browser import browser_control


def _play_youtube(query: str) -> str:
    return browser_control("play_youtube", query=query)


def _play_spotify(query: str, autoplay: bool = True) -> str:
    """Spotify URI scheme ile arama açar."""
    encoded_query = urllib.parse.quote(query.strip())
    search_url = f"spotify:search:{encoded_query}"

    try:
        os.startfile(search_url)
        if autoplay:
            return f"Spotify'da oynatılıyor: {query}"
        return f"Spotify içinde '{query}' araması açıldı."
    except Exception:
        # Spotify Desktop yoksa web'den aç
        web_url = f"https://open.spotify.com/search/{encoded_query}"
        webbrowser.open(web_url)
        return f"Spotify Web'de '{query}' araması açıldı."


def play_media(query: str, provider: str = "auto", autoplay: bool = True) -> str:
    if not query or not query.strip():
        return "Çalınacak içerik belirtilmedi."

    normalized_provider = (provider or "auto").strip().lower()
    if normalized_provider in {"yt", "youtube music"}:
        normalized_provider = "youtube"
    elif normalized_provider in {"apple music", "music", "apple_music"}:
        # Windows'ta Apple Music yok, YouTube'a yönlendir
        normalized_provider = "youtube"

    if normalized_provider == "spotify":
        return _play_spotify(query, autoplay=autoplay)
    if normalized_provider == "youtube":
        return _play_youtube(query)

    # auto: önce Spotify dene, sonra YouTube
    result = _play_spotify(query, autoplay=autoplay)
    if "açılamadı" not in result:
        return result
    return _play_youtube(query)
