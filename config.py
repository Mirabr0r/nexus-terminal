import json

from pathlib import Path

APP_NAME = "NEXUS Terminal"
VERSION = "1.0.0"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"

SETTINGS_FILE = Path(__file__).resolve().parent / "settings.json"

DEFAULT_SETTINGS = {
    "theme": "green",
    "matrix_delay": 0.09,
    "refresh_interval": 1.0,
    "windows_refresh": 3.0,
}

THEMES = ("green", "blue", "amber", "purple", "white")


def load_settings():
    data = DEFAULT_SETTINGS.copy()

    try:
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))

        if isinstance(saved, dict):
            data.update(saved)

    except (OSError, ValueError):
        pass

    if data["theme"] not in THEMES:
        data["theme"] = "green"

    if data["matrix_delay"] not in (0.04, 0.09, 0.15):
        data["matrix_delay"] = 0.09

    if data["refresh_interval"] not in (0.5, 1.0, 2.0):
        data["refresh_interval"] = 1.0

    if data["windows_refresh"] not in (3.0, 5.0, 10.0):
        data["windows_refresh"] = 3.0

    return {key: data[key] for key in DEFAULT_SETTINGS}


def save_settings():
    temporary = SETTINGS_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, indent=4), encoding="utf-8")
    temporary.replace(SETTINGS_FILE)


settings = load_settings()
