"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

import subprocess


# Block dangerous commands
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
        return "No command specified."

    cmd_lower = command.lower()
    stripped = command.strip()

    if stripped.lower().startswith(("del ", "rd ", "rmdir ", "format ", "Remove-Item")):
        return (
            "Security: File or formatting commands are not executed directly. "
            "Try a safer, more narrowly scoped command."
        )

    for blocked in BLOCKED:
        if blocked.lower() in cmd_lower:
            return f"Security: This command is blocked → {blocked}"

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True,
            text=True, timeout=timeout
        )
        output = (result.stdout + result.stderr).strip()
        if not output:
            return "Command executed successfully (no output)."
        # Truncate very long output
        if len(output) > 800:
            output = output[:800] + "\n... (output truncated)"
        return output
    except subprocess.TimeoutExpired:
        return f"Command timed out ({timeout}s)."
    except Exception as e:
        return f"Error: {e}"
