from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui.access import require_access
from database import connect, get_profile
from calculations import goal_estimate
from ui.components import empty_state, eyebrow_title, note_bar, section_header, stat_card

require_access()
from ui.icons import svg
from ui.preferences import load_preferences


LIME = "#B6FF3B"
ORANGE = "#FF9A62"


def _weekly_chart(days):
    """Create a clean Plotly bar chart for workouts over the last seven days."""
    fig = go.Figure(go.Bar(x=days["day"], y=days["sessions"], marker_color=LIME, marker_line_width=0,
                           hovertemplate="%{x}<br>%{y} sessions<extra></extra>"))
    fig.update_layout(height=245, margin=dict(l=8, r=8, t=12, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#A0AE9B", family="Inter"),
                      xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color="#A0AE9B")),
                      yaxis=dict(showgrid=False, zeroline=False, visible=False, rangemode="tozero"),
                      showlegend=False, bargap=0.42)
    return fig


def render():
    """Render database-backed weekly activity, quick actions, recent records, and fuel."""
    profile = get_profile()
    name = load_preferences().get("display_name", "Athul") or "Athul"
    title_col, action_col = st.columns([4, 1.25], vertical_alignment="bottom")
    with title_col:
        eyebrow_title("YOUR PERFORMANCE OVERVIEW", f"Good to see you, {name} {svg('sparkles',18,LIME)}", "Your consistency is building. Here is your progress at a glance.")
    with action_col:
        with st.popover("＋  Log activity", use_container_width=True):
            st.markdown("**What would you like to log?**")
            st.page_link("pages/workouts.py", label="Log a workout", icon=":material/fitness_center:")
            st.page_link("pages/nutrition.py", label="Track a meal", icon=":material/restaurant:")

    today = date.today()
    start = today - timedelta(days=6)
    with connect() as con:
        week_workouts = con.execute("SELECT date, minutes FROM workout_log WHERE date BETWEEN ? AND ?", (start.isoformat(), today.isoformat())).fetchall()
        today_food = con.execute("SELECT COUNT(*), COALESCE(SUM(calories),0), COALESCE(SUM(protein),0) FROM food_log WHERE date=?", (today.isoformat(),)).fetchone()
        recent_workouts = con.execute("SELECT date,exercise,minutes,calories_burned FROM workout_log ORDER BY date DESC,id DESC LIMIT 5").fetchall()
        recent_food = con.execute("SELECT date,food,grams,calories FROM food_log ORDER BY date DESC,id DESC LIMIT 5").fetchall()
    sessions = len(week_workouts)
    active_minutes = sum(float(row[1] or 0) for row in week_workouts)
    meal_count, calories_in, protein_in = today_food
    daily_target = None
    if profile:
        # Keep the overview tied to the same profile-based calculator used on Profile & Goals.
        daily_target = goal_estimate(profile[0], profile[1], profile[2], profile[3], profile[4], profile[5], profile[6])[2]

    cards = st.columns(4, gap="medium")
    values = [
        ("Sessions this week", str(sessions), "sessions", "Last 7 days", "dumbbell", "lime"),
        ("Active minutes", f"{active_minutes:.0f}", "min", "Last 7 days", "activity", "lime"),
        ("Calories logged today", f"{calories_in:.0f}", "kcal", "Food entries today", "nutrition", "orange"),
        ("Meals recorded", str(meal_count), "meals", "Today", "nutrition", "orange"),
    ]
    for col, args in zip(cards, values):
        with col:
            stat_card(*args)

    left, right = st.columns([1.25, 1], gap="medium")
    with left:
        with st.container(border=True):
            section_header("Weekly activity", "Workout sessions recorded across the last seven days.", "MOVEMENT")
            counts = { (today - timedelta(days=i)).isoformat(): 0 for i in range(6, -1, -1) }
            for day, _ in week_workouts:
                if day in counts:
                    counts[day] += 1
            chart_days = pd.DataFrame({"day": [date.fromisoformat(d).strftime("%a") for d in counts], "sessions": list(counts.values())})
            if sessions:
                st.plotly_chart(_weekly_chart(chart_days), use_container_width=True, config={"displayModeBar": False})
            else:
                empty_state("No workouts this week", "Your activity will appear here after your first workout.")
    with right:
        with st.container(border=True):
            section_header("Quick actions", "Keep your activity and meals up to date.", "YOUR NEXT STEP")
            st.page_link("pages/workouts.py", label="Log a workout", icon=":material/fitness_center:")
            st.page_link("pages/nutrition.py", label="Track a meal", icon=":material/restaurant:")
            note_bar("A simple, consistent log makes your personal estimates more useful.")

    left, right = st.columns([1.25, 1], gap="medium")
    with left:
        with st.container(border=True):
            section_header("Recent activity", "Your latest workout and meal records.", "LATEST RECORDS")
            combined = []
            combined.extend((day, f"Workout · {exercise}", f"{minutes:.0f} min") for day, exercise, minutes, _ in recent_workouts)
            combined.extend((day, f"Meal · {food}", f"{grams:.0f} g") for day, food, grams, _ in recent_food)
            combined.sort(key=lambda item: item[0], reverse=True)
            if combined:
                df = pd.DataFrame(combined[:7], columns=["Date", "Activity", "Details"])
                st.dataframe(df, hide_index=True, use_container_width=True)
            else:
                empty_state("Nothing logged yet", "Your activity will appear here after your first workout or meal.")
    with right:
        with st.container(border=True):
            section_header("Fuel snapshot", "Food logged for today.", "FUEL & NUTRITION")
            m1, m2 = st.columns(2)
            m1.metric("Calories entered", f"{calories_in:.0f} kcal")
            m2.metric("Protein entered", f"{protein_in:.1f} g")
            if daily_target:
                progress = min(1.0, calories_in / daily_target) if daily_target > 0 else 0
                st.caption(f"Daily calorie target · {daily_target:.0f} kcal")
                st.progress(progress)
                st.caption(f"{calories_in:.0f} / {daily_target:.0f} kcal")
            else:
                st.caption("Set up Profile & Goals to see your daily calorie target.")
            st.page_link("pages/nutrition.py", label="Open nutrition log", icon=":material/arrow_outward:")
    note_bar("Overview values reflect your saved records. Days without entries are not treated as activity.")


render()





