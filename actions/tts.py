"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

import threading

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False


def speak_text(text: str, on_done=None, blocking: bool = False):
    """
    Reads the text aloud.
    on_done: function to call when reading finishes (optional)
    blocking: If True, waits until done
    """
    if not text or not text.strip():
        if on_done:
            on_done()
        return

    # Truncate very long text (for TTS)
    max_len = 500
    if len(text) > max_len:
        text = text[:max_len] + "..."

    def _run():
        try:
            if HAS_PYTTSX3:
                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()
        except Exception:
            pass
        if on_done:
            on_done()

    if blocking:
        _run()
    else:
        threading.Thread(target=_run, daemon=True).start()


def get_available_voices() -> list[str]:
    """Lists available voices on Windows."""
    try:
        if HAS_PYTTSX3:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            return [v.name for v in voices]
    except Exception:
        pass
    return []
