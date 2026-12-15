from pathlib import Path
import streamlit as st
from ui.access import require_access

require_access()

LANDING_HTML = Path(__file__).resolve().parents[1] / "assets" / "landing.html"

def render():
    """Render the responsive product landing page and its small progressive enhancement script."""
    st.html(LANDING_HTML.read_text(encoding="utf-8"), unsafe_allow_javascript=True)

render()
