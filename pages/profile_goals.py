from datetime import date, timedelta

import pandas as pd
import streamlit as st
from ui.access import require_access
from calculations import ACTIVITY, goal_estimate
from database import connect, get_profile, record_weight, save_profile
from ui.components import empty_state, eyebrow_title, note_bar, section_header, stat_card
from ui.icons import svg

require_access()


def render():
    """Render profile inputs, goal estimates, and today's weight entry."""
    existing = get_profile() or (170.0, 70.0, 20, "Male", "Moderate", "Gain muscle", 75.0)
    height0, weight0, age0, gender0, activity0, goal0, target0 = existing
    title_col, action_col = st.columns([4, 1])
    with title_col:
        eyebrow_title("YOUR FOUNDATION", "Profile & Goals", "Set your details and review estimates based on your current goal.")

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        with st.container(border=True):
            section_header("Personal details", "Your saved profile powers the estimates on this page.", "PROFILE & GOALS")
            with st.form("profile_form"):
                c1, c2 = st.columns(2)
                height = c1.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=float(height0), step=1.0)
                weight = c2.number_input("Current weight (kg)", min_value=20.0, max_value=350.0, value=float(weight0), step=0.1, format="%.1f")
                age = c1.number_input("Age", min_value=13, max_value=100, value=int(age0), step=1)
                genders = ["Male", "Female"]
                gender = c2.selectbox("Gender", genders, index=genders.index(gender0) if gender0 in genders else 0)
                levels = list(ACTIVITY)
                activity = st.selectbox("Activity level", levels, index=levels.index(activity0) if activity0 in levels else 2,
                                        help="Sedentary: little exercise · Light: 1–3 days/week · Moderate: 3–5 · Active: 6–7")
                goals = ["Gain muscle", "Lose fat", "Maintain"]
                goal = st.selectbox("Goal", goals, index=goals.index(goal0) if goal0 in goals else 0)
                target = st.number_input("Target weight (kg)", min_value=20.0, max_value=350.0, value=float(target0), step=0.1, format="%.1f")
                submitted = st.form_submit_button("Save profile", type="primary", use_container_width=True)
            if (goal == "Gain muscle" and target < weight) or (goal == "Lose fat" and target > weight):
                st.warning("Your target weight may conflict with this goal. Review the goal or target before saving.")
            if submitted:
                try:
                    save_profile((height, weight, age, gender, activity, goal, target))
                    record_weight(date.today().isoformat(), weight)
                    st.toast("Profile and goal saved.")
                    st.rerun()
                except (ValueError, TypeError) as exc:
                    st.error(f"We couldn't save those profile details: {exc}")

    bmr, tdee, daily, weeks, advice = goal_estimate(height, weight, age, gender, activity, goal, target)
    bmi = weight / ((height / 100) ** 2)
    with right:
        with st.container(border=True):
            section_header("Your goal summary", "Personal estimates from your profile and selected goal.", "ESTIMATED TARGETS")
            vals = [
                ("BMI", f"{bmi:.1f}", "body mass index", "activity"),
                ("BMR", f"{bmr:.0f}", "kcal/day at rest", "activity"),
                ("Maintenance calories (TDEE)", f"{tdee:.0f}", "kcal/day to maintain", "chart"),
                ("Daily calorie target", f"{daily:.0f}", "kcal/day for selected goal", "nutrition"),
                ("Estimated time to target", f"{weeks:.1f}" if weeks is not None else "—", "weeks" if weeks is not None else "Not estimated", "calendar"),
            ]
            for label, value, unit, icon_name in vals:
                st.markdown(f'<div style="display:flex;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid #1C261C"><span class="icon-tile">{svg(icon_name,18,"#B6FF3B")}</span><div style="flex:1"><div class="muted">{label}</div><div style="font:600 20px Space Grotesk;color:#F2F5EE">{value} <span style="font:400 12px Inter;color:#A0AE9B">{unit}</span></div></div></div>', unsafe_allow_html=True)
            st.markdown(f'<p class="muted" style="margin-top:12px">{advice}</p>', unsafe_allow_html=True)

    weight_col, history_col = st.columns([1, 1.4], gap="large")
    with weight_col:
        with st.container(border=True):
            section_header("Log today's weight", "Record today's check-in.", "QUICK INPUT")
            with st.form("today_weight_form"):
                today_weight = st.number_input("Weight (kg)", min_value=20.0, max_value=350.0, value=float(weight), step=0.1, format="%.1f", key="today_weight_input")
                logged = st.form_submit_button("Save today's weight", type="primary", use_container_width=True)
            if logged:
                try:
                    record_weight(date.today().isoformat(), today_weight)
                    st.toast("Today's weight was recorded.")
                    st.rerun()
                except (ValueError, TypeError) as exc:
                    st.error(f"We couldn't record that weight: {exc}")
    with history_col:
        with st.container(border=True):
            section_header("Recent weigh-ins", eyebrow="WEIGHT HISTORY")
            with connect() as con:
                rows = con.execute("SELECT date, weight FROM weight_log WHERE is_demo=0 ORDER BY date DESC LIMIT 5").fetchall()
            if rows:
                st.dataframe(pd.DataFrame(rows, columns=["Date", "Weight (kg)"]), hide_index=True, use_container_width=True)
            else:
                empty_state("No weight history yet", "Log a weight to begin tracking your progress.")
    if age < 18:
        note_bar("For anyone under 18, weight and calorie goals should be discussed with a parent or guardian and a qualified health professional.")
    else:
        note_bar("These simplified estimates are based on the profile values you enter. They are not medical advice.")


render()


