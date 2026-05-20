"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

import os
import subprocess
import shutil


# Short name to app path mapping (Windows)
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
    """Opens an app, returns success/error message."""
    if not app_name:
        return "No application name specified."

    normalized = app_name.lower().strip()
    resolved = APP_ALIASES.get(normalized, app_name)

    try:
        # If it's a URI scheme (like ms-settings:), open with os.startfile
        if resolved.endswith(":"):
            os.startfile(resolved)
            return f"{app_name} opened."

         # If it's in PATH, run directly
        if shutil.which(resolved):
            subprocess.Popen(
                [resolved],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.DETACHED_PROCESS
                | subprocess.CREATE_NEW_PROCESS_GROUP
            )
            return f"{resolved} opened."

        # Last resort: try Start-Process
        result = subprocess.run(
            ["powershell", "-Command", f'Start-Process "{resolved}"'],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return f"{app_name} opened."
        return f"'{app_name}' not found or could not be opened."

    except subprocess.TimeoutExpired:
        return f"Timeout while opening '{app_name}'."
    except Exception as e:
        return f"Error: {e}"
