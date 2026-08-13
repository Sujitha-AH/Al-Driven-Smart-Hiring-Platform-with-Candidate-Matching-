"""
app.py — Main Entry Point
------------------------------------------------------------------
This is the ONLY file you run: `streamlit run app.py`

What it does:
1. Sets page config + injects the Copilot-style theme.
2. Initializes the SQLite database (utils/db.py).
3. Gates the app behind HR Login until authenticated.
4. Initializes shared session state (utils/session.py).
5. Renders a sidebar with all workflow steps + a logout button.
6. Calls the render() function of whichever module is selected.

Every module in modules/ is a self-contained page with a single
render() function. This file just routes between them — it holds
NO business logic itself.
------------------------------------------------------------------
"""

import streamlit as st

from utils.styling import inject_global_css
from utils.session import init_session_state, WORKFLOW_STEPS
from utils.ollama_client import is_ollama_available
from utils import db

from modules import (
    login,
    dashboard,
    job_description,
    resume_intake,
    resume_matching,
    skill_gap,
    candidate_ranking,
    interview_questions,
    interview_rounds,
    resume_chat,
    email_generator,
    analytics_dashboard,
    final_decision,
    onboarding,
    talent_management,
)

# Maps sidebar labels -> module render functions
PAGE_MAP = {
    "HR Dashboard": dashboard,
    "Job Description & Bias Audit": job_description,
    "Upload & Parse Resumes (AI)": resume_intake,
    "Resume Matching (AI)": resume_matching,
    "Skill Gap Analyzer": skill_gap,
    "Candidate Ranking (AI)": candidate_ranking,
    "Interview Assistance & Screening (AI)": interview_questions,
    "Interview Rounds & Scheduling": interview_rounds,
    "Resume Chat (AI)": resume_chat,
    "Email Generator (AI)": email_generator,
    "Analytics Dashboard": analytics_dashboard,
    "Final Decision": final_decision,
    "Onboarding & Employee Conversion": onboarding,
    "Talent Management": talent_management,
}

PAGE_ICONS = {
    "HR Dashboard": "🧭", "Job Description & Bias Audit": "📄",
    "Upload & Parse Resumes (AI)": "📤",
    "Resume Matching (AI)": "🎯", "Skill Gap Analyzer": "📊",
    "Candidate Ranking (AI)": "🏆", "Interview Assistance & Screening (AI)": "🎙️",
    "Interview Rounds & Scheduling": "🗓️",
    "Resume Chat (AI)": "💬", "Email Generator (AI)": "✉️",
    "Analytics Dashboard": "📈", "Final Decision": "🏁",
    "Onboarding & Employee Conversion": "🧾",
    "Talent Management": "🌱",
}


def main():
    st.set_page_config(
        page_title="AI Recruitment & Talent Management Copilot",
        page_icon="🧭",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_global_css()
    db.init_db()
    st.session_state.setdefault("authenticated", False)

    # ---- HR Login gate: nothing else renders until signed in ----
    if not st.session_state.authenticated:
        login.render()
        return

    init_session_state()

    with st.sidebar:
        st.markdown(
            "<h2 style='margin-bottom:0;'>🧭 Recruitment Copilot</h2>"
            "<p style='color:#9AA4B2;font-size:0.85rem;'>AI Talent Management Suite</p>",
            unsafe_allow_html=True,
        )

        hr_user = st.session_state.get("hr_user", {})
        st.caption(f"Signed in as **{hr_user.get('full_name') or hr_user.get('username', 'HR User')}**")
        if st.button("🚪 Log Out"):
            st.session_state.authenticated = False
            st.session_state.hr_user = None
            st.rerun()

        if is_ollama_available():
            st.success("Ollama (Llama 3.2) connected", icon="🟢")
        else:
            st.error("Ollama not reachable — run `ollama serve`", icon="🔴")

        st.markdown("---")
        selected = st.radio(
            "Workflow",
            WORKFLOW_STEPS,
            format_func=lambda p: f"{PAGE_ICONS.get(p, '')}  {p}",
            index=WORKFLOW_STEPS.index(st.session_state.current_page),
            label_visibility="collapsed",
        )
        st.session_state.current_page = selected

        st.markdown("---")
        st.caption("Built with Streamlit + Ollama (Llama 3.2) + SQLite · Local, private inference")

    PAGE_MAP[selected].render()


if __name__ == "__main__":
    main()
