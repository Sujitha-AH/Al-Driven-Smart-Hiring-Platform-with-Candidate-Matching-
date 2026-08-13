"""
modules/talent_management.py — Talent Management
------------------------------------------------------------------
This is the "after the hire" half of the project — everything before
this module (Job Description through Final Decision) is Recruitment;
this module is Talent Management proper. It only makes sense to run
against candidates who've been Shortlisted (i.e. effectively hired
in this simulation), and covers four things a real Talent Management
function does once someone joins:

  Tab 1 — Onboarding Plan (AI): a 30-60-90 day plan tailored to the
          new hire's role and existing skill profile.
  Tab 2 — Skill Development Plan (AI): a personalized training plan
          that closes the specific skill gaps identified earlier in
          the pipeline (reuses Skill Gap Analyzer's logic).
  Tab 3 — Career Growth Path (AI): plausible next-role progression
          based on current skills and experience level.
  Tab 4 — Retention Analytics: manager-level dashboard on retention,
          tenure, attrition risk, and engagement — dummy historical
          data, same spirit as the Recruitment Analytics Dashboard.
------------------------------------------------------------------
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.styling import page_header
from utils.ollama_client import ask_llm
from utils.dummy_data import RETENTION_ANALYTICS

ONBOARDING_PROMPT = """
You are an HR onboarding specialist. Create a 30-60-90 day onboarding
plan for a new hire joining as {job_title}.

New hire: {name}
Skills: {skills}
Experience: {experience} years
Known skill gaps for this role: {gaps}

Write a concise 30-60-90 day plan (a short paragraph for each phase)
covering ramp-up, early contributions, and full ownership. Keep it
practical and specific to their background, not generic.
"""

SKILL_DEV_PROMPT = """
You are a Learning & Development advisor. This employee just joined
as {job_title} with these skills: {skills} and {experience} years of
experience. The role ideally requires: {required_skills}.

Write a personalized 90-day skill development plan: 3-4 specific
learning actions (courses, internal shadowing, projects) that close
their gaps, ordered by priority. Be concise and specific.
"""

CAREER_PATH_PROMPT = """
You are a career development advisor. This employee is currently a
{job_title} with skills: {skills} and {experience} years of experience.

Suggest a realistic 2-step career progression path over the next
3-5 years (e.g. next role, then the role after that), with a one-line
reason for each step based on their current profile.
"""


def render():
    page_header("🌱", "Talent Management", "Onboarding, growth, and retention for candidates who join")

    candidates = st.session_state.candidates
    employed = [c for c in candidates if c["status"] == "Employee"]
    shortlisted = [c for c in candidates if c["status"] == "Shortlisted"]

    if employed:
        pool = employed
    elif shortlisted:
        st.info(
            "No candidates have been formally converted to Employees yet (see "
            "'Onboarding & Employee Conversion'). Showing shortlisted candidates for now.",
            icon="💡",
        )
        pool = shortlisted
    else:
        st.warning(
            "No candidates are Shortlisted or converted to Employee yet — Talent Management "
            "picks up after onboarding. Showing all candidates below so you can still preview this module.",
            icon="⚠️",
        )
        pool = candidates

    names = [c["name"] for c in pool]
    selected_name = st.selectbox("Select employee (shortlisted candidate)", names)
    candidate = next(c for c in pool if c["name"] == selected_name)
    jd = st.session_state.job_description

    tab_onboard, tab_skill, tab_career, tab_retention = st.tabs(
        ["🧭 Onboarding Plan", "📈 Skill Development", "🚀 Career Growth", "📊 Retention Analytics"]
    )

    # ================= TAB 1: Onboarding =================
    with tab_onboard:
        st.caption("A 30-60-90 day plan tailored to this new hire's background.")
        if st.button("🧠 Generate Onboarding Plan", key="gen_onboard"):
            gap_note = st.session_state.skill_gap_results.get(candidate["id"], "Not yet analyzed")
            with st.spinner("AI is drafting the onboarding plan..."):
                plan = ask_llm(
                    ONBOARDING_PROMPT.format(
                        job_title=jd["title"],
                        name=candidate["name"],
                        skills=", ".join(candidate["skills"]) if candidate["skills"] else "Unknown",
                        experience=candidate["experience_years"],
                        gaps=gap_note,
                    )
                )
            st.session_state.onboarding_plans[candidate["id"]] = plan

        plan = st.session_state.onboarding_plans.get(candidate["id"])
        if plan:
            st.markdown(f'<div class="ai-box">🧠 {plan}</div>', unsafe_allow_html=True)
        else:
            st.info("Click above to generate a 30-60-90 day onboarding plan.", icon="💡")

    # ================= TAB 2: Skill Development =================
    with tab_skill:
        st.caption("A personalized 90-day training plan that closes this employee's specific skill gaps.")
        if st.button("🧠 Generate Skill Development Plan", key="gen_skilldev"):
            with st.spinner("AI is building the development plan..."):
                plan = ask_llm(
                    SKILL_DEV_PROMPT.format(
                        job_title=jd["title"],
                        skills=", ".join(candidate["skills"]) if candidate["skills"] else "Unknown",
                        experience=candidate["experience_years"],
                        required_skills=", ".join(jd["required_skills"]),
                    )
                )
            st.session_state.skill_dev_plans[candidate["id"]] = plan

        plan = st.session_state.skill_dev_plans.get(candidate["id"])
        if plan:
            st.markdown(f'<div class="ai-box">🧠 {plan}</div>', unsafe_allow_html=True)
        else:
            st.info("Click above to generate a personalized skill development plan.", icon="💡")

    # ================= TAB 3: Career Growth =================
    with tab_career:
        st.caption("A realistic next-few-years career progression path based on current profile.")
        if st.button("🧠 Generate Career Growth Path", key="gen_career"):
            with st.spinner("AI is mapping a career path..."):
                path = ask_llm(
                    CAREER_PATH_PROMPT.format(
                        job_title=jd["title"],
                        skills=", ".join(candidate["skills"]) if candidate["skills"] else "Unknown",
                        experience=candidate["experience_years"],
                    )
                )
            st.session_state.career_paths[candidate["id"]] = path

        path = st.session_state.career_paths.get(candidate["id"])
        if path:
            st.markdown(f'<div class="ai-box">🧠 {path}</div>', unsafe_allow_html=True)
        else:
            st.info("Click above to generate a career growth path.", icon="💡")

    # ================= TAB 4: Retention Analytics =================
    with tab_retention:
        st.caption("Manager-level view of retention and engagement across departments (historical sample data).")
        data = RETENTION_ANALYTICS

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Retention Rate by Department")
            fig = go.Figure(go.Bar(
                x=data["departments"], y=data["retention_rate"], marker_color="#3B2F63",
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#211B2E", margin=dict(t=10, b=10, l=10, r=10), height=300,
                yaxis_title="Retention %",
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("##### Attrition Risk Distribution")
            fig2 = px.pie(
                names=list(data["attrition_risk"].keys()),
                values=list(data["attrition_risk"].values()),
                hole=0.55,
                color_discrete_sequence=["#1C7C4D", "#C77D2B", "#B33A2E"],
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", font_color="#211B2E",
                margin=dict(t=10, b=10, l=10, r=10), height=300,
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("##### Employee Engagement Trend")
        fig3 = go.Figure(go.Scatter(
            x=data["engagement_trend"]["quarters"], y=data["engagement_trend"]["scores"],
            mode="lines+markers", line=dict(color="#C77D2B", width=3),
        ))
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#211B2E", margin=dict(t=10, b=10, l=10, r=10), height=260,
            yaxis_title="Engagement Score",
        )
        st.plotly_chart(fig3, use_container_width=True)
