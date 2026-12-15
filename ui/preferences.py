import json
import os
from pathlib import Path

PREFERENCES_PATH = Path(os.environ.get("FITPREDICT_PREFS_PATH", Path(__file__).resolve().parents[1] / "fitpredict_preferences.json"))

def load_preferences():
    """Read local display and UI preferences without changing the SQLite schema."""
    try:
        value = json.loads(PREFERENCES_PATH.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}

def save_preferences(values):
    """Persist display and UI preferences in a small local JSON sidecar."""
    PREFERENCES_PATH.write_text(json.dumps(values, indent=2), encoding="utf-8")
