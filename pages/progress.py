from datetime import date, timedelta
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui.access import require_access
from database import connect, get_profile
from ui.components import eyebrow_title, section_header, note_bar, empty_state

require_access()

def render():
    """Render entered workout, calorie, and weight history with export controls."""
    eyebrow_title("YOUR HISTORY, IN FOCUS", "Progress & patterns", "Review trends from the records you entered.")
    with connect() as db:
        workouts=db.execute("SELECT date,COUNT(*),SUM(minutes) FROM workout_log GROUP BY date ORDER BY date").fetchall()
        foods=db.execute("SELECT date,SUM(calories) FROM food_log GROUP BY date ORDER BY date").fetchall()
        weights=db.execute("SELECT date,weight FROM weight_log ORDER BY date").fetchall()
    lime="#B6FF3B"; orange="#FF9A62"
    def chart(rows, title, color, target=None):
        """Build a minimal transparent Plotly history chart."""
        fig=go.Figure(go.Scatter(x=[r[0] for r in rows],y=[r[1] for r in rows],mode="lines+markers",line=dict(color=color),marker=dict(color=color)))
        if target is not None: fig.add_hline(y=target,line_dash="dash",line_color=orange)
        fig.update_layout(title=title,height=260,margin=dict(l=8,r=8,t=35,b=8),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#A0AE9B",xaxis=dict(showgrid=False),yaxis=dict(showgrid=False))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    a,b=st.columns(2)
    with a,st.container(border=True):
        section_header("Sessions by day",eyebrow="MOVEMENT")
        if workouts: chart([(r[0],r[1]) for r in workouts],"",lime)
        else: empty_state("No sessions yet","Workout records will appear here.")
    with b,st.container(border=True):
        section_header("Entered calories",eyebrow="FUEL & NUTRITION")
        if foods: chart(foods,"",orange)
        else: empty_state("No food records yet","Logged calories will appear here.")
    profile=get_profile()
    with st.container(border=True):
        section_header("Weight over time",eyebrow="BODY WEIGHT")
        if weights: chart(weights,"",lime,profile[6] if profile else None)
        else: empty_state("No weigh-ins yet","Log your weight in Profile & Goals.")
    st.subheader("Monthly activity")
    active={r[0] for r in workouts}|{r[0] for r in foods}
    if active:
        month=date.today().replace(day=1); days=pd.date_range(month,date.today())
        st.dataframe(pd.DataFrame({"Date":[d.date().isoformat() for d in days],"Logged": ["●" if d.date().isoformat() in active else "" for d in days]}),hide_index=True,use_container_width=True)
    else: empty_state("No activity this month","Days with records will be highlighted here.")
    st.download_button("Export records as CSV",pd.DataFrame(workouts,columns=["Date","Sessions","Minutes"]).to_csv(index=False),"progress.csv","text/csv")
    note_bar("Charts reflect records you entered. Missing values are not inferred.")

render()
