import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
NEWS_DIR = DATA_DIR / "news"
SETTINGS_FILE = DATA_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "schedule": {
        "mode": "interval",
        "interval_minutes": 60,
        "fixed_times": ["09:30", "12:00", "15:00"],
        "enabled": True,
    },
    "deepseek": {
        "api_key": "",
        "model": "deepseek-chat",
        "base_url": "https://api.deepseek.com",
    },
    "sources": {"cls": True, "eastmoney": True, "sina": True},
}


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    save_settings(DEFAULT_SETTINGS)
    return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )
