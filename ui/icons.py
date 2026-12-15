from __future__ import annotations

import streamlit as st


def _icon(name: str, size: int = 20, color: str = "currentColor") -> str:
    """Return a thin-stroke inline SVG for a known Lucide-style icon."""
    paths = {
        "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
        "dashboard": '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
        "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        "nutrition": '<path d="M12 3v18M5 7c0-2 2-4 4-4v8c-2 0-4-2-4-4ZM19 3c-2 2-3 5-3 8h3v10"/>',
        "dumbbell": '<path d="m6.5 6.5 11 11M21 21l-1-1M3 3l1 1m3.5-3.5L6 5l13 13 4.5-1.5M1.5 7.5 5 6l13 13-1.5 3.5"/>',
        "brain": '<path d="M12 18V5a3 3 0 0 0-5.7-1.3A4 4 0 0 0 4 11a4 4 0 0 0 2 7.5A3 3 0 0 0 12 18ZM12 5a3 3 0 0 1 5.7-1.3A4 4 0 0 1 20 11a4 4 0 0 1-2 7.5A3 3 0 0 1 12 18"/>',
        "chart": '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-5 5"/>',
        "settings": '<circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.4 1.1-1.4 2.4-1.7-.6a8 8 0 0 1-1.5.9l-.3 1.8h-2.8l-.3-1.8a8 8 0 0 1-1.5-.9l-1.7.6-1.4-2.4 1.4-1.1a7 7 0 0 1 0-1.8l-1.4-1.1 1.4-2.4 1.7.6a8 8 0 0 1 1.5-.9l.3-1.8h2.8l.3 1.8a8 8 0 0 1 1.5.9l1.7-.6 1.4 2.4-1.4 1.1a7 7 0 0 1 0 1.8Z"/>',
        "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/>',
        "arrow": '<path d="M7 17 17 7M7 7h10v10"/>',
        "bolt": '<path d="m13 2-3 9h7L9 22l2-9H4l9-11Z"/>',
        "chevron": '<path d="m9 18 6-6-6-6"/>',
        "plus": '<path d="M12 5v14M5 12h14"/>',
        "sparkles": '<path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3ZM19 14l1 3 3 1-3 1-1 3-1-3-3-1 3-1 1-3Z"/>',
        "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4m0-4h.01"/>',
    }
    body = paths.get(name, paths["activity"])
    return f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'


def icon(name: str, size: int = 20, color: str = "currentColor") -> None:
    """Render a trusted inline icon as HTML."""
    st.markdown(_icon(name, size, color), unsafe_allow_html=True)


def svg(name: str, size: int = 20, color: str = "currentColor") -> str:
    """Expose SVG markup to components that compose HTML strings."""
    return _icon(name, size, color)
