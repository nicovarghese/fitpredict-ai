from pathlib import Path

import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "assets" / "data"
FOOD_CSV = DATA_DIR / "food_database_clean.csv"
WORKOUT_CSV = DATA_DIR / "workouts.csv"


@st.cache_data(show_spinner=False)
def load_food_catalog():
    """Load the supplied nutrition catalog without changing its source file."""
    if not FOOD_CSV.exists():
        return pd.DataFrame()
    return pd.read_csv(FOOD_CSV, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def load_workout_catalog():
    """Load exercise MET values and categories from the supplied CSV."""
    if not WORKOUT_CSV.exists():
        return pd.DataFrame()
    return pd.read_csv(WORKOUT_CSV, encoding="utf-8-sig")


def number_or_zero(value):
    """Convert a catalog field to a finite float, using zero for blanks."""
    try:
        result = float(value)
        return result if pd.notna(result) else 0.0
    except (TypeError, ValueError):
        return 0.0


def has_macros(row):
    """Interpret the source catalog's macro-availability marker."""
    value = row.get("has_macros", False)
    return str(value).strip().lower() in {"true", "1", "yes"}
