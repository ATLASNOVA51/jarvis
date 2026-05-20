"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

from __future__ import annotations

import os
import subprocess
import urllib.parse
import webbrowser

from actions.browser import browser_control


def _play_youtube(query: str) -> str:
    return browser_control("play_youtube", query=query)


def _play_spotify(query: str, autoplay: bool = True) -> str:
    """Opens search via Spotify URI scheme."""
    encoded_query = urllib.parse.quote(query.strip())
    search_url = f"spotify:search:{encoded_query}"

    try:
        os.startfile(search_url)
        if autoplay:
            return f"Playing on Spotify: {query}"
        return f"Search for '{query}' opened in Spotify."
    except Exception:
        # Spotify Desktop not available, open via web
        web_url = f"https://open.spotify.com/search/{encoded_query}"
        webbrowser.open(web_url)
        return f"Search for '{query}' opened on Spotify Web."


def play_media(query: str, provider: str = "auto", autoplay: bool = True) -> str:
    if not query or not query.strip():
        return "No content specified to play."

    normalized_provider = (provider or "auto").strip().lower()
    if normalized_provider in {"yt", "youtube music"}:
        normalized_provider = "youtube"
    elif normalized_provider in {"apple music", "music", "apple_music"}:
        # On Windows, Apple Music is not available, redirect to YouTube
        normalized_provider = "youtube"

    if normalized_provider == "spotify":
        return _play_spotify(query, autoplay=autoplay)
    if normalized_provider == "youtube":
        return _play_youtube(query)

    # auto: try Spotify first, then YouTube
    result = _play_spotify(query, autoplay=autoplay)
    if "açılamadı" not in result:
        return result
    return _play_youtube(query)
