from datetime import date, timedelta
import streamlit as st
from ui.access import require_access
import plotly.graph_objects as go
from database import connect, get_profile
from calculations import goal_estimate
from ui.components import eyebrow_title, section_header, note_bar, empty_state

require_access()

def render():
    """Show transparent formula estimates based only on days with food records."""
    eyebrow_title("TRANSPARENT ANALYTICS", "AI Prediction", "A personal baseline built from the records you have entered.")
    profile = get_profile()
    with connect() as db:
        logged = db.execute("SELECT date,SUM(calories) FROM food_log GROUP BY date ORDER BY date DESC").fetchall()
        weights = db.execute("SELECT date,weight FROM weight_log ORDER BY date DESC LIMIT 2").fetchall()
        workouts = db.execute("SELECT COUNT(*) FROM workout_log").fetchone()[0]
    st.container(border=True)
    with st.container(border=True):
        section_header("Your current baseline", "Estimates use recorded food days only; missing days are excluded.", "PERSONAL BASELINE")
        st.write("Your entries provide a starting point for understanding weight and energy trends.")
    period = st.segmented_control("Estimate period", [7,30,90], default=30, format_func=lambda x:f"{x} days")
    threshold = 3
    enough = len([r for r in logged if date.today()-timedelta(days=period or 30) <= date.fromisoformat(r[0]) <= date.today()]) >= threshold
    if not enough: st.warning("Fewer than 3 logged food days in this period. Estimates are rough; unlogged days are not counted as zero intake.")
    if profile:
        bmr,tdee,targetcal,weeks,_=goal_estimate(*profile)
        recent=[float(r[1]) for r in logged if date.today()-timedelta(days=period or 30)<=date.fromisoformat(r[0])<=date.today()]
        avg=sum(recent)/len(recent) if recent else None
        delta=((avg-tdee)* (period or 30)/7700) if avg is not None else None
        cards=st.columns(4)
        for col,label,value in zip(cards,["Predicted weight change","Net calories / day","Progress to target","Muscle vs fat estimate"],[f"{delta:+.1f} kg" if delta is not None else "Insufficient data",f"{avg-tdee:+.0f} kcal" if avg is not None else "Insufficient data",f"{abs(profile[6]-profile[1]):.1f} kg remaining", "Formula assumptions apply"]):
            with col, st.container(border=True): st.caption(label); st.subheader(value); st.caption("Estimate" if enough else "Insufficient data")
        st.progress(min(1,len(logged)/14),text=f"{min(len(logged),14)} / 14 days logged for personalization")
    else: empty_state("Profile needed","Set up Profile & Goals to calculate your baseline.")
    for idx,title,msg in [("01","Energy balance","Logged intake is compared with estimated maintenance calories."),("02","Consistency","More logged days make the average more representative."),("03","Training context",f"{workouts} workouts are recorded.")]:
        with st.container(border=True): st.caption(idx+" · INSIGHT"); st.subheader(title); st.write(msg); st.caption("On track" if enough else "Insufficient data")
    note_bar("Estimates from your own logs, not medical advice or a guarantee of future results. Muscle/fat split is not measured; it assumes energy balance and a simplified 7,700 kcal per kg conversion.")

render()
