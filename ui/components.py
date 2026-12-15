import streamlit as st
from ui.icons import svg


def eyebrow_title(eyebrow, title, subtitle=None):
    """Render a page header with eyebrow, title, and optional subtitle."""
    sub = f'<p>{subtitle}</p>' if subtitle else ''
    st.markdown(f'<div class="hero"><div><div class="eyebrow">{eyebrow}</div><h1>{title}</h1>{sub}</div></div>', unsafe_allow_html=True)


def section_header(title, subtitle=None, eyebrow=None):
    """Render a consistent card title with its uppercase eyebrow label."""
    label = eyebrow or title
    st.markdown(f'<div class="eyebrow">{label}</div><div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="muted">{subtitle}</p>', unsafe_allow_html=True)


def stat_card(label, value, unit="", caption="", icon_name="activity", accent="lime"):
    """Render a compact statistic card with an icon, value, and caption."""
    color = "#FF9A62" if accent == "orange" else "#B6FF3B"
    tile = "icon-tile orange" if accent == "orange" else "icon-tile"
    st.markdown(f'<div class="card"><div class="{tile}">{svg(icon_name,20,color)}</div><div class="eyebrow" style="margin-top:14px">{label}</div><div style="font:600 27px Space Grotesk;color:#F2F5EE;margin:4px 0">{value} <span style="font:400 13px Inter;color:#A0AE9B">{unit}</span></div><div class="muted">{caption}</div></div>', unsafe_allow_html=True)


def metric_card(label, value, help_text=None):
    """Render a native Streamlit metric with an optional explanation."""
    st.metric(label, value, help=help_text)


def empty_state(title, message):
    """Show a centered activity icon and short guidance when no records exist."""
    st.markdown(f'<div class="empty-state"><div class="icon-tile">{svg("activity",22,"#B6FF3B")}</div><div style="color:#F2F5EE;font-weight:600">{title}</div><div class="muted" style="margin-top:5px">{message}</div></div>', unsafe_allow_html=True)


def note_bar(message):
    """Render a bordered informational note with a circle info icon."""
    st.markdown(f'<div class="note-bar">{svg("info",18,"#A0AE9B")}<span>{message}</span></div>', unsafe_allow_html=True)


def macro_bar(label, value, maximum, color="#B6FF3B"):
    """Render a labeled progress indicator for a macro target."""
    st.caption(f"{label}: {value:.1f} g")
    st.progress(min(1.0, max(0.0, value / maximum)) if maximum else 0.0)
