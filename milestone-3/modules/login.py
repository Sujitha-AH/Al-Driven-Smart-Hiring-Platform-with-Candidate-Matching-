"""
modules/login.py — HR Login
------------------------------------------------------------------
Gate in front of the whole app. Only authorized HR personnel or
administrators can get past this screen — everything downstream
(dashboard, job postings, candidates, interviews, onboarding,
employees) assumes an authenticated HR session.

Rendered full-page (no sidebar) by app.py until st.session_state
.authenticated is True.
------------------------------------------------------------------
"""

import streamlit as st
from utils import db

DEFAULT_HINT = "Default account — username: `admin`  ·  password: `admin123`"


def render():
    st.markdown(
        """
        <div style="max-width:420px; margin: 8vh auto 0 auto; text-align:center;">
            <div style="font-size:2.4rem;">🧭</div>
            <h1 style="margin-bottom:0;">Recruitment Copilot</h1>
            <p style="color:#6B6478;">AI Talent Management Suite — HR Sign In</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([1, 1.3, 1])
    with center:
        tab_login, tab_signup = st.tabs(["🔐 Sign In", "🆕 Create HR Account"])

        with tab_login:
            st.caption(DEFAULT_HINT)
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            if st.button("Sign In", use_container_width=True):
                user = db.verify_hr_login(username.strip(), password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.hr_user = user
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        with tab_signup:
            st.caption("For a second HR user / admin on this deployment.")
            new_username = st.text_input("Choose a username", key="signup_username")
            new_full_name = st.text_input("Full name", key="signup_fullname")
            new_password = st.text_input("Choose a password", type="password", key="signup_password")
            if st.button("Create Account", use_container_width=True):
                if not new_username.strip() or not new_password:
                    st.error("Username and password are required.")
                elif db.create_hr_user(new_username.strip(), new_password, new_full_name.strip()):
                    st.success("HR account created. Switch to the Sign In tab to log in.")
                else:
                    st.error("That username is already taken.")
