"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

import subprocess


# Tehlikeli komutları engelle
BLOCKED = [
    "format c:",
    "format d:",
    "del /s /q c:",
    "rd /s /q c:",
    "shutdown",
    "restart",
    "Remove-Item -Recurse -Force C:",
    ":(){:|:&};:",
    "diskpart",
]


def shell_run(command: str, timeout: int = 30) -> str:
    if not command:
        return "Komut belirtilmedi."

    cmd_lower = command.lower()
    stripped = command.strip()

    if stripped.lower().startswith(("del ", "rd ", "rmdir ", "format ", "Remove-Item")):
        return (
            "Güvenlik: Dosya veya biçimlendirme komutları doğrudan çalıştırılmıyor. "
            "Daha güvenli ve dar kapsamlı bir komut dene."
        )

    for blocked in BLOCKED:
        if blocked.lower() in cmd_lower:
            return f"Güvenlik: Bu komut engellendi → {blocked}"

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True,
            text=True, timeout=timeout
        )
        output = (result.stdout + result.stderr).strip()
        if not output:
            return "Komut başarıyla çalıştı (çıktı yok)."
        # Çok uzun çıktıları kırp
        if len(output) > 800:
            output = output[:800] + "\n... (çıktı kısaltıldı)"
        return output
    except subprocess.TimeoutExpired:
        return f"Komut zaman aşımına uğradı ({timeout}s)."
    except Exception as e:
        return f"Hata: {e}"
