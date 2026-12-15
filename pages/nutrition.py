from datetime import date, timedelta

import pandas as pd
import streamlit as st
from ui.access import require_access

from database import connect, get_profile
from ui.components import empty_state, note_bar, section_header
from ui.data_sources import has_macros, load_food_catalog, number_or_zero

require_access()



def _food_values(food, grams):
    """Scale catalog calories and macros from 100 grams to the entered amount."""
    factor = grams / 100.0
    return tuple(number_or_zero(food.get(field, 0)) * factor for field in
                 ("calories_per_100g", "protein", "carbs", "fat"))


def _add_food(day, food, grams):
    """Insert one food record using the existing food_log columns."""
    calories, protein, carbs, fat = _food_values(food, grams)
    with connect() as con:
        con.execute("INSERT INTO food_log(date,food,grams,calories,protein,carbs,fat) VALUES(?,?,?,?,?,?,?)",
                    (day, str(food["food_name"]), grams, calories, protein, carbs, fat))


def _day_totals(day):
    """Return totals and records for one day without altering the stored schema."""
    with connect() as con:
        totals = con.execute("SELECT COUNT(*),COALESCE(SUM(calories),0),COALESCE(SUM(protein),0),COALESCE(SUM(carbs),0),COALESCE(SUM(fat),0) FROM food_log WHERE date=?", (day,)).fetchone()
        rows = con.execute("SELECT id,food,grams,calories,protein,carbs,fat,is_demo FROM food_log WHERE date=? ORDER BY id", (day,)).fetchall()
    return totals, rows

def _shift_nutrition_day(days):
    """Move the selected nutrition date before its date widget is rendered."""
    st.session_state["nutrition_day"] += timedelta(days=days)


def render():
    """Render food search, logging, editing, templates, and daily nutrition totals."""
    catalog = load_food_catalog()
    if "nutrition_day" not in st.session_state:
        st.session_state["nutrition_day"] = date.today()
    st.markdown('<div class="eyebrow">FUEL & NUTRITION</div><h1>Nutrition log</h1><p class="muted">Record meals and review the nutrients you have entered.</p>', unsafe_allow_html=True)
    prev_col, date_col, next_col, add_col = st.columns([.7, 2, .7, 1.2], vertical_alignment="bottom")
    with prev_col:
        st.button("← Previous day", key="nutrition_prev", use_container_width=True,
                  on_click=_shift_nutrition_day, args=(-1,))
    with date_col:
        selected_day = st.date_input("Log date", key="nutrition_day")
    with next_col:
        st.button("Next day →", key="nutrition_next", use_container_width=True,
                  on_click=_shift_nutrition_day, args=(1,))
    with add_col:
        if st.button("＋ Add meal", type="primary", use_container_width=True, key="toggle_add_meal"):
            st.session_state["show_meal_panel"] = not st.session_state.get("show_meal_panel", False)
    day = selected_day.isoformat()

    if st.session_state.get("show_meal_panel", False):
        with st.container(border=True):
            section_header("Add a meal", "Choose a food, set an amount, and review the estimate before saving.", "NEW FOOD ENTRY")
            if catalog.empty:
                st.error(f"Food catalog not found. Expected file: {load_food_catalog.__globals__['FOOD_CSV']}")
            else:
                categories = ["All categories"] + sorted(catalog["category"].dropna().astype(str).unique().tolist())
                category = st.selectbox("Food category", categories, key="food_category")
                subset = catalog if category == "All categories" else catalog[catalog["category"].astype(str) == category]
                term = st.text_input("Search foods", key="food_search", placeholder="Search by food name")
                if term:
                    subset = subset[subset["food_name"].astype(str).str.contains(term, case=False, na=False)]
                subset = subset.sort_values("food_name")
                if subset.empty:
                    st.info("No foods match that search. Try a different name or category.")
                else:
                    names = subset["food_name"].astype(str).tolist()
                    food_name = st.selectbox("Food", names, key="selected_food")
                    food = subset[subset["food_name"].astype(str) == food_name].iloc[0]
                    serving_g = number_or_zero(food.get("serving_g"))
                    serving_desc = str(food.get("serving_desc", "")).strip()
                    use_serving = False
                    servings = 1.0
                    grams = 100.0
                    if serving_g > 0:
                        amount_mode = st.selectbox("Amount method", ["Enter grams", f"Quick serving · {serving_desc or f'{serving_g:g} g'}"], key="food_amount_mode")
                        use_serving = amount_mode.startswith("Quick serving")
                    if use_serving:
                        servings = st.number_input("Number of servings", min_value=0.25, max_value=100.0, value=1.0, step=0.25, key="food_servings")
                        grams = serving_g * servings
                    else:
                        grams = st.number_input("Amount (grams)", min_value=1, max_value=10000, value=100, step=1, key="food_grams")
                    calories, protein, carbs, fat = _food_values(food, grams)
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Calories", f"{calories:.0f} kcal")
                    c2.metric("Protein", f"{protein:.1f} g" if has_macros(food) else "Unavailable")
                    c3.metric("Carbohydrate", f"{carbs:.1f} g" if has_macros(food) else "Unavailable")
                    c4.metric("Fat", f"{fat:.1f} g" if has_macros(food) else "Unavailable")
                    if not has_macros(food):
                        st.caption("Macros not available for this food in the source catalog.")
                    if st.button("Add to today's log", type="primary", key="save_food_entry"):
                        try:
                            _add_food(day, food, grams)
                            st.session_state["show_meal_panel"] = False
                            st.toast("Meal added to your nutrition log.")
                            st.rerun()
                        except (ValueError, TypeError, KeyError) as exc:
                            st.error(f"We couldn't add this food: {exc}")

    totals, rows = _day_totals(day)
    with st.container(border=True):
        section_header("Daily totals", "Totals include all food records for the selected date.", "YOUR INTAKE")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Calories", f"{totals[1]:.0f} kcal")
        m2.metric("Protein", f"{totals[2]:.1f} g")
        m3.metric("Carbohydrate", f"{totals[3]:.1f} g")
        m4.metric("Fat", f"{totals[4]:.1f} g")
        profile = get_profile()
        if profile and profile[1] > 0:
            protein_per_kg = totals[2] / float(profile[1])
            if profile[5] == "Gain muscle":
                st.caption(f"Protein: {protein_per_kg:.1f} g/kg · Muscle-gain guideline: 1.6 g/kg ({1.6 * float(profile[1]):.1f} g/day).")
                st.progress(min(1.0, protein_per_kg / 1.6))
            else:
                st.caption(f"Protein per current body weight: {protein_per_kg:.1f} g/kg.")
        else:
            st.caption("Add a current weight in Profile & Goals to see protein per kg.")

    st.markdown('<div class="eyebrow">MEAL HISTORY</div><div class="section-title">Food records</div>', unsafe_allow_html=True)
    name_filter = st.text_input("Filter by food name", key="meal_filter", placeholder="Filter this day's records")
    visible_rows = [row for row in rows if name_filter.casefold() in row[1].casefold()]
    if not visible_rows:
        empty_state("No meals for this day", "Your activity will appear here after your first meal.")
    for row in visible_rows:
        rid, name, old_grams, kcal, protein, carbs, fat, is_demo = row
        food_match = catalog[catalog["food_name"].astype(str) == name] if not catalog.empty else pd.DataFrame()
        food = food_match.iloc[0] if not food_match.empty else None
        macros_ok = has_macros(food) if food is not None else True
        with st.container(border=True):
            a, b, c, d = st.columns([2.2, 1, 1, 1.1], vertical_alignment="center")
            a.markdown(f"**{name}**  \n{day} · Food log · {old_grams:.0f} g" + (" · Demo" if is_demo else ""))
            b.metric("Calories", f"{kcal:.0f} kcal")
            c.metric("Protein", f"{protein:.1f} g" if macros_ok else "Unavailable")
            with d:
                with st.form(f"edit_food_{rid}"):
                    new_grams = st.number_input("Grams", min_value=1, max_value=10000, value=int(round(old_grams)), step=1, key=f"meal_grams_{rid}")
                    update = st.form_submit_button("Save grams", use_container_width=True)
                delete = st.button("Delete meal", key=f"delete_meal_{rid}", use_container_width=True)
            if update:
                if food is not None:
                    vals = _food_values(food, new_grams)
                else:
                    ratio = new_grams / old_grams if old_grams else 0
                    vals = (kcal * ratio, protein * ratio, carbs * ratio, fat * ratio)
                with connect() as con:
                    con.execute("UPDATE food_log SET grams=?,calories=?,protein=?,carbs=?,fat=? WHERE id=?", (new_grams, *vals, rid))
                st.toast("Meal amount updated.")
                st.rerun()
            if delete:
                with connect() as con:
                    con.execute("DELETE FROM food_log WHERE id=?", (rid,))
                st.toast("Meal removed.")
                st.rerun()

    with st.expander("Meal templates", expanded=False):
        templates = st.session_state.setdefault("meal_templates", {})
        if rows:
            names = sorted(templates)
            template_name = st.text_input("Template name", key="new_meal_template_name", placeholder="For example, usual breakfast")
            if st.button("Save this day as a template", key="save_meal_template"):
                if not template_name.strip():
                    st.error("Enter a name for this meal template.")
                else:
                    templates[template_name.strip()] = [(row[1], row[2]) for row in rows]
                    st.toast("Meal template saved for this session.")
                    st.rerun()
        if templates:
            selected_template = st.selectbox("Saved templates", sorted(templates), key="selected_meal_template")
            if st.button("Add template to selected date", key="readd_meal_template"):
                try:
                    for food_name, amount in templates[selected_template]:
                        match = catalog[catalog["food_name"].astype(str) == food_name]
                        if not match.empty:
                            _add_food(day, match.iloc[0], amount)
                    st.toast("Template added to the selected date.")
                    st.rerun()
                except (ValueError, TypeError, KeyError) as exc:
                    st.error(f"We couldn't add the template: {exc}")
        else:
            st.caption("Save a day's food records to reuse them as a template.")

    with st.expander("Constant intake simulator", expanded=False):
        section_header("Constant intake simulator", "A simple formula-only scenario using the saved profile.", "SCENARIO")
        profile = get_profile()
        if not profile:
            st.info("Save Profile & Goals before using the simulator.")
        else:
            from calculations import goal_estimate
            tdee = goal_estimate(profile[0], profile[1], profile[2], profile[3], profile[4], "Maintain", profile[1])[1]
            sim_c1, sim_c2 = st.columns(2)
            intake = sim_c1.number_input("Daily calorie intake (kcal)", min_value=0, max_value=10000, value=int(round(tdee)), step=50, key="sim_intake")
            days = sim_c2.selectbox("Scenario length", [14, 30, 60, 90], key="sim_days")
            change = (intake - tdee) * days / 7700
            st.metric("Estimated weight change", f"{change:+.1f} kg", help="Formula scenario: (intake − maintenance) × days ÷ 7,700 kcal/kg.")
            st.caption("This scenario does not use missing days as food records and is not a forecast.")
    note_bar("Nutrition values come from the selected food source. Foods marked macros not available contribute calories only to the macro display.")


render()
