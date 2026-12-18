"""Multi-language helper (English, Telugu, Hindi) backed by structured JSON locale files."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Dict
import streamlit as st

LOCALES_DIR = Path(__file__).resolve().parent / "locales"

LANGUAGE_LABELS = {
    "en": "English",
    "te": "తెలుగు (Telugu)",
    "hi": "हिन्दी (Hindi)",
}


@lru_cache(maxsize=3)
def load_locale(lang: str) -> Dict:
    code = lang if lang in ("en", "te", "hi") else "en"
    path = LOCALES_DIR / f"{code}.json"
    if not path.exists():
        path = LOCALES_DIR / "en.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def t(dotted_key: str, default: str = "") -> str:
    """Resolve nested translation key like 'nav.dashboard' for the active UI language."""
    lang = st.session_state.get("language", "en")
    data = load_locale(lang)
    cur = data
    for part in dotted_key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            cur = None
            break
    if isinstance(cur, str):
        return cur
    # Fallback to English
    en_cur = load_locale("en")
    for part in dotted_key.split("."):
        if isinstance(en_cur, dict) and part in en_cur:
            en_cur = en_cur[part]
        else:
            return default or dotted_key
    return en_cur if isinstance(en_cur, str) else (default or dotted_key)
