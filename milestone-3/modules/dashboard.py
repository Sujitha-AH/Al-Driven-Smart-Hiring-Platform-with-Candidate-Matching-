"""
modules/dashboard.py — Module 1: HR Dashboard
------------------------------------------------------------------
Landing page. Gives a bird's-eye view of the current requisition:
pipeline KPIs, status funnel, and a shortcut into the workflow.
------------------------------------------------------------------
"""

import streamlit as st
import plotly.graph_objects as go
from utils.styling import page_header, status_badge

STATUS_ORDER = ["Not Reviewed", "Shortlisted", "Hold", "Rejected"]
STATUS_COLORS = {
    "Not Reviewed": "#6C63FF",
    "Shortlisted": "#00D4B4",
    "Hold": "#FFC107",
    "Rejected": "#FF5252",
}


def render():
    page_header("🧭", "HR Dashboard", "Recruitment Copilot — live pipeline overview")

    candidates = st.session_state.candidates
    jd = st.session_state.job_description

    # ---- KPI row ----
    total = len(candidates)
    shortlisted = sum(1 for c in candidates if c["status"] == "Shortlisted")
    hold = sum(1 for c in candidates if c["status"] == "Hold")
    rejected = sum(1 for c in candidates if c["status"] == "Rejected")
    employees = len(st.session_state.get("employees", []))
    matched = len(st.session_state.match_results)
    avg_score = (
        sum(r["overall_score"] for r in st.session_state.match_results.values()) / matched
        if matched else 0
    )

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    for col, label, value in zip(
        [c1, c2, c3, c4, c5, c6],
        ["Total Candidates", "Shortlisted", "On Hold", "Rejected", "Employees", "Avg. Match Score"],
        [total, shortlisted, hold, rejected, employees, f"{avg_score:.0f}%" if matched else "—"],
    ):
        with col:
            st.markdown(
                f'<div class="metric-card"><div style="color:#9AA4B2;font-size:0.8rem;">{label}</div>'
                f'<div style="font-size:1.7rem;font-weight:700;margin-top:4px;">{value}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    left, right = st.columns([1.3, 1])

    with left:
        st.markdown("#### Active Requisition")
        st.markdown(
            f"""
            <div class="glass-card">
                <b>{jd['title']}</b> &nbsp;·&nbsp; {jd['department']} &nbsp;·&nbsp; {jd['location']}<br>
                <span style="color:#9AA4B2;">Experience required: {jd['experience_required']}</span>
                <div style="margin-top:10px;">
                    {''.join(f'<span class="badge badge-violet" style="margin-right:6px;">{s}</span>' for s in jd['required_skills'])}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Candidate Pipeline")
        for c in candidates:
            score = st.session_state.match_results.get(c["id"], {}).get("overall_score")
            score_txt = f"{score}%" if score is not None else "Not matched yet"
            st.markdown(
                f"""
                <div class="glass-card" style="margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <b>{c['name']}</b> <span style="color:#9AA4B2;font-size:0.85rem;"> · {c['experience_years']} yrs · {c['education']}</span>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:0.8rem;color:#9AA4B2;">{score_txt}</div>
                        {status_badge(c['status'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right:
        st.markdown("#### Status Funnel")
        counts = [sum(1 for c in candidates if c["status"] == s) for s in STATUS_ORDER]
        fig = go.Figure(
            go.Funnel(
                y=STATUS_ORDER,
                x=counts,
                marker={"color": [STATUS_COLORS[s] for s in STATUS_ORDER]},
                textinfo="value+percent initial",
            )
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#211B2E",
            margin=dict(t=10, b=10, l=10, r=10),
            height=340,
        )
        st.plotly_chart(fig, use_container_width=True)

        st.info(
            "👉 Use the sidebar to move through the pipeline: "
            "Job Description → Upload Resumes → AI Parsing → Matching → "
            "Ranking → Recommendation → Final Decision.",
            icon="💡",
        )
