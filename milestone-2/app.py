"""
app.py — Main Entry Point
------------------------------------------------------------------
This is the ONLY file you run: `streamlit run app.py`

What it does:
1. Sets page config + injects the dark Copilot-style theme.
2. Initializes shared session state (utils/session.py).
3. Renders a sidebar with all 14 workflow steps.
4. Calls the render() function of whichever module is selected.

Every module in modules/ is a self-contained page with a single
render() function. This file just routes between them — it holds
NO business logic itself.
------------------------------------------------------------------
"""

import streamlit as st

from utils.styling import inject_global_css
from utils.session import init_session_state, WORKFLOW_STEPS
from utils.ollama_client import is_ollama_available

from modules import (
    dashboard,
    job_description,
    resume_intake,
    resume_matching,
    skill_gap,
    candidate_ranking,
    interview_questions,
    resume_chat,
    email_generator,
    analytics_dashboard,
    final_decision,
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
    "Interview Questions (AI)": interview_questions,
    "Resume Chat (AI)": resume_chat,
    "Email Generator (AI)": email_generator,
    "Analytics Dashboard": analytics_dashboard,
    "Final Decision": final_decision,
    "Talent Management": talent_management,
}

PAGE_ICONS = {
    "HR Dashboard": "🧭", "Job Description & Bias Audit": "📄",
    "Upload & Parse Resumes (AI)": "📤",
    "Resume Matching (AI)": "🎯", "Skill Gap Analyzer": "📊",
    "Candidate Ranking (AI)": "🏆", "Interview Questions (AI)": "❓",
    "Resume Chat (AI)": "💬", "Email Generator (AI)": "✉️",
    "Analytics Dashboard": "📈", "Final Decision": "🏁",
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
    init_session_state()

    with st.sidebar:
        st.markdown(
            "<h2 style='margin-bottom:0;'>🧭 Recruitment Copilot</h2>"
            "<p style='color:#9AA4B2;font-size:0.85rem;'>AI Talent Management Suite</p>",
            unsafe_allow_html=True,
        )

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
        st.caption("Built with Streamlit + Ollama (Llama 3.2) · Local, private inference")

    PAGE_MAP[selected].render()


if __name__ == "__main__":
    main()
