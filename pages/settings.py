import io
import pandas as pd
import streamlit as st
from ui.access import require_access
from database import connect, get_profile
from demo_data import load_demo, clear_demo
from ui.components import eyebrow_title, section_header, note_bar
from ui.preferences import load_preferences, save_preferences

require_access()

def _csv_export():
    """Export all user records as a single CSV with a record-type column."""
    with connect() as db:
        profile=pd.read_sql_query("SELECT * FROM profile",db)
        foods=pd.read_sql_query("SELECT * FROM food_log",db)
        workouts=pd.read_sql_query("SELECT * FROM workout_log",db)
        weights=pd.read_sql_query("SELECT * FROM weight_log",db)
    frames=[]
    for name,frame in [("profile",profile),("food",foods),("workout",workouts),("weight",weights)]:
        frame.insert(0,"record_type",name); frames.append(frame)
    return pd.concat(frames,ignore_index=True,sort=False).to_csv(index=False).encode()

def render():
    """Render local account information, preferences, data export, and privacy actions."""
    eyebrow_title("PREFERENCES & PRIVACY","Settings","Manage your local profile and saved records.")
    profile=get_profile(); name="Guest"
    c1,c2=st.columns([1,1],gap="large")
    with c1,st.container(border=True):
        section_header("Account details",eyebrow="LOCAL ACCOUNT")
        saved_preferences = load_preferences()
        name=st.text_input("Display name",value=saved_preferences.get("display_name", "Athul"),key="settings_name")
        st.caption("Database file")
        from database import DB_PATH
        st.code(str(DB_PATH),language=None)
        section_header("Preferences",eyebrow="YOUR WORKSPACE")
        unit=st.radio("Weight unit",["kg","lb"],horizontal=True,index=0 if saved_preferences.get("weight_unit","kg")=="kg" else 1)
        protein=st.toggle("Show protein guideline reminders",value=saved_preferences.get("protein_warnings",True))
        if st.button("Save preferences",type="primary",use_container_width=True):
            save_preferences({"display_name":name.strip() or "Athul","weight_unit":unit,"protein_warnings":protein})
            st.toast("Preferences saved.")
    with c2,st.container(border=True):
        section_header("Privacy controls",eyebrow="YOUR DATA")
        st.write("Export a copy of records stored in this local database.")
        st.download_button("Export my data (CSV)",_csv_export(),"fitpredict-data.csv","text/csv",use_container_width=True)
        st.divider(); st.markdown("**Demo data**")
        with connect() as db: demo_count=sum(db.execute(f"SELECT COUNT(*) FROM {t} WHERE is_demo=1").fetchone()[0] for t in ["food_log","workout_log","weight_log","measurements"])
        if demo_count: st.warning(f"Demo data is active ({demo_count} demo records). It is labelled in logs.")
        else: st.caption("No demo records are currently loaded.")
        a,b=st.columns(2)
        if a.button("Load demo data",use_container_width=True):
            st.session_state["choose_demo_level"] = True
        if st.session_state.get("choose_demo_level", False):
            @st.dialog("Choose a demo profile")
            def choose_demo_profile():
                """Let the presenter choose a one-week sample-data scenario."""
                level=st.radio("Select the activity and nutrition pattern",["Weak","Moderate","Beast"],horizontal=True)
                descriptions={"Weak":"Irregular meals and no workouts.","Moderate":"Some workouts and several days of meals.","Beast":"Consistent training and daily goal-focused meals."}
                st.caption(descriptions[level])
                if st.button("Load this demo",type="primary",use_container_width=True):
                    clear_demo()
                    if load_demo(level): st.toast(f"{level} demo data loaded.")
                    st.session_state["choose_demo_level"] = False
                    st.rerun()
            choose_demo_profile()
        if b.button("Clear demo data",use_container_width=True):
            clear_demo(); st.toast("Demo records cleared."); st.rerun()
        st.divider(); st.markdown("**Delete all records**")
        st.caption("This permanently removes profile, food, workout, weight, and measurement records.")
        confirm=st.checkbox("I understand this deletion is permanent",key="confirm_delete_all")
        if st.button("Delete all records",disabled=not confirm,type="secondary",use_container_width=True):
            with connect() as db:
                for table in ("food_log","workout_log","weight_log","measurements","profile"): db.execute(f"DELETE FROM {table}")
            st.session_state["confirm_delete_all"]=False; st.toast("All records deleted."); st.rerun()
    note_bar("Your data is stored in the local SQLite database shown above.")

render()
