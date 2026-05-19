"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

import os
import subprocess
import shutil


# Kısa isimden uygulama yoluna eşleme (Windows)
APP_ALIASES = {
    "chrome":      "chrome",
    "google chrome": "chrome",
    "firefox":     "firefox",
    "edge":        "msedge",
    "terminal":    "wt",
    "cmd":         "cmd",
    "powershell":  "powershell",
    "explorer":    "explorer",
    "finder":      "explorer",
    "spotify":     "spotify",
    "vscode":      "code",
    "vs code":     "code",
    "code":        "code",
    "notion":      "notion",
    "slack":       "slack",
    "discord":     "discord",
    "whatsapp":    "whatsapp",
    "telegram":    "telegram",
    "zoom":        "zoom",
    "mail":        "outlook",
    "outlook":     "outlook",
    "calculator":  "calc",
    "hesap makinesi": "calc",
    "notepad":     "notepad",
    "not defteri": "notepad",
    "paint":       "mspaint",
    "ayarlar":     "ms-settings:",
    "settings":    "ms-settings:",
    "task manager": "taskmgr",
    "görev yöneticisi": "taskmgr",
    "takvim":      "outlookcal:",
    "calendar":    "outlookcal:",
    "photos":      "ms-photos:",
    "fotoğraflar": "ms-photos:",
    "maps":        "bingmaps:",
    "haritalar":   "bingmaps:",
    "docker":      "docker",
    "postman":     "postman",
}


def open_app(app_name: str) -> str:
    """Uygulamayı açar, başarı/hata mesajı döndürür."""
    if not app_name:
        return "Uygulama adı belirtilmedi."

    normalized = app_name.lower().strip()
    resolved = APP_ALIASES.get(normalized, app_name)

    try:
        # URI scheme ise (ms-settings: gibi) os.startfile ile aç
        if resolved.endswith(":"):
            os.startfile(resolved)
            return f"{app_name} açıldı."

        # PATH'te varsa doğrudan çalıştır
        if shutil.which(resolved):
            subprocess.Popen(
                [resolved],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.DETACHED_PROCESS
                | subprocess.CREATE_NEW_PROCESS_GROUP
            )
            return f"{resolved} açıldı."

        # Son çare: Start-Process ile dene
        result = subprocess.run(
            ["powershell", "-Command", f'Start-Process "{resolved}"'],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return f"{app_name} açıldı."
        return f"'{app_name}' bulunamadı veya açılamadı."

    except subprocess.TimeoutExpired:
        return f"'{app_name}' açılırken zaman aşımı."
    except Exception as e:
        return f"Hata: {e}"
