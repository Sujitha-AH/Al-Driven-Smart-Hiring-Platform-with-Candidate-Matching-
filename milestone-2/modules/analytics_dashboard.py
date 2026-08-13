"""
modules/analytics_dashboard.py — Module 13: Recruitment Analytics Dashboard
------------------------------------------------------------------
Higher-level view across the whole hiring funnel: trends over time,
sourcing mix, time-to-hire — the kind of view an HR manager (not
just a recruiter working one requisition) would want to see.
Uses ANALYTICS_HISTORY dummy data blended with live session data.
------------------------------------------------------------------
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.styling import page_header
from utils.dummy_data import ANALYTICS_HISTORY


def render():
    page_header("📈", "Recruitment Analytics Dashboard", "Funnel trends, sourcing mix, and time-to-hire")

    hist = ANALYTICS_HISTORY
    candidates = st.session_state.candidates

    # ---- KPI row (blends live pipeline with historical dummy stats) ----
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="metric-card"><div style="color:#9AA4B2;font-size:0.8rem;">This Month Applications</div>'
            f'<div style="font-size:1.7rem;font-weight:700;">{hist["applications"][-1]}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="metric-card"><div style="color:#9AA4B2;font-size:0.8rem;">Avg. Time to Hire</div>'
            f'<div style="font-size:1.7rem;font-weight:700;">{hist["avg_time_to_hire_days"][-1]} days</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        conv = (hist["hired"][-1] / hist["applications"][-1]) * 100
        st.markdown(
            f'<div class="metric-card"><div style="color:#9AA4B2;font-size:0.8rem;">Conversion Rate</div>'
            f'<div style="font-size:1.7rem;font-weight:700;">{conv:.1f}%</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f'<div class="metric-card"><div style="color:#9AA4B2;font-size:0.8rem;">Active Pipeline (live)</div>'
            f'<div style="font-size:1.7rem;font-weight:700;">{len(candidates)}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Applications vs Shortlisted vs Hired")
        fig = go.Figure()
        for key, color in [("applications", "#6C63FF"), ("shortlisted", "#00D4B4"), ("hired", "#FFC107")]:
            fig.add_trace(go.Scatter(
                x=hist["months"], y=hist[key], mode="lines+markers",
                name=key.capitalize(), line=dict(color=color, width=3),
            ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#211B2E", margin=dict(t=10, b=10, l=10, r=10), height=320,
            legend=dict(orientation="h", y=-0.2),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Candidate Sourcing Mix")
        fig2 = px.pie(
            names=list(hist["source_breakdown"].keys()),
            values=list(hist["source_breakdown"].values()),
            hole=0.55,
            color_discrete_sequence=["#6C63FF", "#00D4B4", "#FFC107", "#FF5252"],
        )
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#211B2E",
            margin=dict(t=10, b=10, l=10, r=10), height=320,
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Time to Hire Trend (days)")
    fig3 = go.Figure(go.Bar(
        x=hist["months"], y=hist["avg_time_to_hire_days"],
        marker_color="#00D4B4",
    ))
    fig3.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#211B2E", margin=dict(t=10, b=10, l=10, r=10), height=280,
    )
    st.plotly_chart(fig3, use_container_width=True)
