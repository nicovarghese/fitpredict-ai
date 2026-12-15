from datetime import date
import streamlit as st
from ui.access import require_access
from database import initialize, get_profile
from ui.styles import apply_styles
from ui.icons import svg
from ui.preferences import load_preferences

require_access()
apply_styles()
initialize()

PAGES = [
    ("Home", "home.py", "home"),
    ("Overview", "overview.py", "dashboard"),
    ("Profile & Goals", "profile_goals.py", "user"),
    ("Nutrition", "nutrition.py", "nutrition"),
    ("Workouts", "workouts.py", "dumbbell"),
    ("AI Prediction", "ai_prediction.py", "brain"),
    ("Progress", "progress.py", "chart"),
    ("Settings", "settings.py", "settings"),
]
page_specs = [st.Page(f"pages/{file}", title=title, url_path=title.lower().replace(" & ", "-").replace(" ", "-")) for title, file, _ in PAGES]
current_page = st.navigation(page_specs, position="hidden")


active = current_page.title if current_page else "Overview"
preferences = load_preferences()
display_name = preferences.get("display_name", "Athul") or "Athul"
header_cols=st.columns([1.2,8],gap="small",vertical_alignment="center")
with header_cols[0]:
    st.page_link("pages/home.py", label="fitpredict.ai", icon=":material/fitness_center:")
with header_cols[1]:
    visible_pages = [page for page in PAGES if page[0] != "Home"]
    navcols=st.columns(len(visible_pages),gap="small")
    for col,(title,file,icon) in zip(navcols,visible_pages):
        with col:
            st.page_link(f"pages/{file}",label=title)
with st.container(horizontal=True, horizontal_alignment="right"):
    if st.session_state.get("fitpredict_authenticated") and st.button("Sign out", key="fitpredict_sign_out"):
        st.session_state.pop("fitpredict_authenticated", None)
        st.rerun()

if active != "Home":
    st.markdown(f'<div class="breadcrumb"><span>Workspace &nbsp; / &nbsp; {active}</span><span>{svg("calendar",16,"#A0AE9B")} &nbsp; {date.today().strftime("%B %d, %Y")} &nbsp; <b style="color:#F2F5EE">{display_name[:1].upper()}</b> &nbsp; {display_name}</span></div>', unsafe_allow_html=True)
current_page.run()
