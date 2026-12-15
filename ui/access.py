"""Single-owner password gate for a hosted FitPredict instance."""
import hmac
import os

import streamlit as st


def require_access() -> None:
    """Require the deployment password on Render while keeping local dev friction-free."""
    password = os.environ.get("FITPREDICT_ACCESS_PASSWORD", "")
    on_render = bool(os.environ.get("RENDER"))

    if on_render and not password:
        st.error("The app is not configured yet. Add FITPREDICT_ACCESS_PASSWORD in the hosting environment.")
        st.stop()

    if not password:
        return

    if st.session_state.get("fitpredict_authenticated"):
        return

    st.title("FitPredict AI")
    st.caption("Sign in to your private fitness workspace.")
    with st.form("fitpredict_sign_in"):
        submitted_password = st.text_input("Access password", type="password")
        submitted = st.form_submit_button("Continue", type="primary")
    if submitted:
        if hmac.compare_digest(submitted_password, password):
            st.session_state["fitpredict_authenticated"] = True
            st.rerun()
        st.error("That password was not recognized.")
    st.stop()
