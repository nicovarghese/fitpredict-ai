from datetime import date, timedelta

import pandas as pd
import streamlit as st
from ui.access import require_access

from database import connect, get_profile
from ui.components import empty_state, note_bar, section_header
from ui.data_sources import load_workout_catalog, number_or_zero

require_access()


def _catalog_item(catalog, name):
    """Return the matching exercise row or None when the catalog has no match."""
    if catalog.empty:
        return None
    rows = catalog[catalog["exercise_name"].astype(str) == name]
    return rows.iloc[0] if not rows.empty else None


def _burn(met, weight_kg, minutes):
    """Apply the existing MET × body weight × time formula for calories burned."""
    return met * weight_kg * (minutes / 60.0)


def _insert_workout(day, exercise, sets, reps, minutes, calories):
    """Save a workout using the existing workout_log schema."""
    with connect() as con:
        con.execute("INSERT INTO workout_log(date,exercise,sets,reps,minutes,calories_burned) VALUES(?,?,?,?,?,?)",
                    (day, exercise, sets, reps, minutes, calories))

def _shift_workout_day(days):
    """Move the selected workout date before its date widget is rendered."""
    st.session_state["workout_day"] += timedelta(days=days)


def render():
    """Render workout logging, MET previews, editable history, and routine presets."""
    catalog = load_workout_catalog()
    profile = get_profile()
    if "workout_day" not in st.session_state:
        st.session_state["workout_day"] = date.today()
    st.markdown('<div class="eyebrow">STRENGTH & MOVEMENT</div><h1>Workout log</h1><p class="muted">Record training sessions using the current profile weight for calorie estimates.</p>', unsafe_allow_html=True)
    a, b, c, d = st.columns([.7, 2, .7, 1.2], vertical_alignment="bottom")
    with a:
        st.button("← Previous day", key="workout_prev", use_container_width=True,
                  on_click=_shift_workout_day, args=(-1,))
    with b:
        selected_day = st.date_input("Workout date", key="workout_day")
    with c:
        st.button("Next day →", key="workout_next", use_container_width=True,
                  on_click=_shift_workout_day, args=(1,))
    with d:
        if st.button("＋ Log workout", type="primary", use_container_width=True, key="toggle_workout_panel"):
            st.session_state["show_workout_panel"] = not st.session_state.get("show_workout_panel", False)
    day = selected_day.isoformat()

    if st.session_state.get("show_workout_panel", False):
        with st.container(border=True):
            section_header("Log a workout", "Choose an exercise and review the calorie estimate before saving.", "NEW TRAINING ENTRY")
            if catalog.empty:
                st.error(f"Exercise catalog not found. Expected file: {WORKOUT_CSV}")
            elif not profile:
                st.warning("Save your current weight in Profile & Goals before recording a workout.")
            else:
                category_col = "category" if "category" in catalog.columns else "type"
                categories = ["All categories"] + sorted(catalog[category_col].dropna().astype(str).unique().tolist())
                category = st.selectbox("Exercise category", categories, key="exercise_category")
                subset = catalog if category == "All categories" else catalog[catalog[category_col].astype(str) == category]
                if subset.empty:
                    st.info("No exercises match that search. Try a different name or category.")
                else:
                    exercise = st.selectbox("Search and select exercise", subset["exercise_name"].astype(str).tolist(), key="selected_exercise", help="Type to search the exercise list.")
                    item = _catalog_item(subset, exercise)
                    met = number_or_zero(item.get("MET_value"))
                    c1, c2, c3 = st.columns(3)
                    sets = c1.number_input("Sets", min_value=1, max_value=100, value=3, step=1, key="workout_sets")
                    reps = c2.number_input("Reps per set", min_value=1, max_value=1000, value=10, step=1, key="workout_reps")
                    minutes = c3.number_input("Duration (minutes)", min_value=1, max_value=1440, value=30, step=1, key="workout_minutes")
                    calories = _burn(met, float(profile[1]), minutes)
                    st.metric("Estimated calories burned", f"{calories:.0f} kcal")
                    st.caption(f"Formula: {met:.1f} MET × {float(profile[1]):.1f} kg × {minutes / 60:.2f} hours.")
                    if st.button("Save workout", type="primary", key="save_workout_entry"):
                        try:
                            _insert_workout(day, exercise, sets, reps, minutes, calories)
                            st.session_state["show_workout_panel"] = False
                            st.toast("Workout logged.")
                            st.rerun()
                        except (ValueError, TypeError) as exc:
                            st.error(f"We couldn't save this workout: {exc}")

    with st.expander("Workout presets", expanded=False):
        presets = st.session_state.setdefault("workout_presets", {})
        if catalog.empty:
            st.caption(f"Load {WORKOUT_CSV.name} to create workout presets.")
        else:
            categories = ["All categories"] + sorted(catalog["category" if "category" in catalog else "type"].dropna().astype(str).unique().tolist())
            category = st.selectbox("Preset exercise category", categories, key="preset_exercise_category")
            subset = catalog if category == "All categories" else catalog[catalog["category" if "category" in catalog else "type"].astype(str) == category]
            preset_exercise = st.selectbox("Exercise for preset", subset["exercise_name"].astype(str).tolist(), key="preset_exercise")
            p1, p2, p3 = st.columns(3)
            preset_sets = p1.number_input("Preset sets", 1, 100, 3, key="preset_sets")
            preset_reps = p2.number_input("Preset reps", 1, 1000, 10, key="preset_reps")
            preset_minutes = p3.number_input("Preset duration (minutes)", 1, 1440, 30, key="preset_minutes")
            preset_name = st.text_input("Routine name", key="preset_name", placeholder="For example, upper body")
            if st.button("Save routine preset", key="save_workout_preset"):
                if not preset_name.strip():
                    st.error("Enter a name for this routine.")
                else:
                    presets[preset_name.strip()] = (preset_exercise, int(preset_sets), int(preset_reps), int(preset_minutes))
                    st.toast("Routine saved for this session.")
                    st.rerun()
            if presets:
                selected_preset = st.selectbox("Saved routines", sorted(presets), key="selected_workout_preset")
                if st.button("Use this routine", key="use_workout_preset"):
                    exercise, sets, reps, minutes = presets[selected_preset]
                    st.session_state["selected_exercise"] = exercise
                    st.session_state["workout_sets"] = sets
                    st.session_state["workout_reps"] = reps
                    st.session_state["workout_minutes"] = minutes
                    st.session_state["show_workout_panel"] = True
                    st.rerun()

    with connect() as con:
        rows = con.execute("SELECT id,exercise,sets,reps,minutes,calories_burned,is_demo FROM workout_log WHERE date=? ORDER BY id DESC", (day,)).fetchall()
    name_filter = st.text_input("Search workout history", key="workout_filter", placeholder="Search exercise or category")
    visible_rows = []
    for row in rows:
        item = _catalog_item(catalog, row[1])
        category_text = str(item.get("category", item.get("type", ""))) if item is not None else ""
        if name_filter.casefold() in f"{row[1]} {category_text}".casefold():
            visible_rows.append(row)
    with st.container(border=True):
        section_header("Training history", "Edit the logged sets, reps, and duration for this day.", "SESSION DETAILS")
        if not visible_rows:
            empty_state("No workouts for this day", "Your activity will appear here after your first workout.")
        for row in visible_rows:
            rid, exercise, old_sets, old_reps, old_minutes, burned, is_demo = row
            item = _catalog_item(catalog, exercise)
            category = str(item.get("category", item.get("type", "Exercise"))) if item is not None else "Exercise"
            with st.container(border=True):
                h1, h2, h3 = st.columns([2, 1, 1], vertical_alignment="center")
                h1.markdown(f"**{exercise}**  \n{category}" + (" · Demo" if is_demo else ""))
                h2.metric("Duration", f"{old_minutes:.0f} min")
                h3.metric("Calories burned", f"{burned:.0f} kcal")
                with st.form(f"edit_workout_{rid}"):
                    f1, f2, f3, f4 = st.columns([1, 1, 1, 1.2], vertical_alignment="bottom")
                    new_sets = f1.number_input("Sets", 1, 100, int(old_sets), key=f"sets_{rid}")
                    new_reps = f2.number_input("Reps", 1, 1000, int(old_reps), key=f"reps_{rid}")
                    new_minutes = f3.number_input("Minutes", 1, 1440, int(round(old_minutes)), key=f"minutes_{rid}")
                    saved = f4.form_submit_button("Save changes", use_container_width=True)
                removed = st.button("Delete workout", key=f"delete_workout_{rid}")
                if saved:
                    if item is None or not profile:
                        st.error("Exercise details or current profile weight are unavailable, so calories cannot be recalculated.")
                    else:
                        new_burn = _burn(number_or_zero(item.get("MET_value")), float(profile[1]), new_minutes)
                        with connect() as con:
                            con.execute("UPDATE workout_log SET sets=?,reps=?,minutes=?,calories_burned=? WHERE id=?", (new_sets, new_reps, new_minutes, new_burn, rid))
                        st.toast("Workout details updated.")
                        st.rerun()
                if removed:
                    with connect() as con:
                        con.execute("DELETE FROM workout_log WHERE id=?", (rid,))
                    st.toast("Workout removed.")
                    st.rerun()
    if rows:
        total_minutes = sum(float(row[4]) for row in rows)
        total_burned = sum(float(row[5]) for row in rows)
        t1, t2, t3 = st.columns(3)
        t1.metric("Workouts today", len(rows))
        t2.metric("Training time", f"{total_minutes:.0f} min")
        t3.metric("Calories burned", f"{total_burned:.0f} kcal")
    note_bar("Calorie estimates use MET × current profile weight × duration. Historical values reflect the weight used when they were logged.")


render()
