"""
modules/skill_gap.py — Module 6: Skill Gap Analyzer
------------------------------------------------------------------
Visual + AI-narrated breakdown of which required skills a candidate
has, is missing, or partially covers, using a Plotly radar chart
plus an LLM explanation of how significant each gap is.
------------------------------------------------------------------
"""

import streamlit as st
import plotly.graph_objects as go
from utils.styling import page_header
from utils.ollama_client import ask_llm

GAP_PROMPT_TEMPLATE = """
You are an HR skills advisor. The role requires: {required_skills}.
The candidate {name} has these skills: {cand_skills}.

In 3-4 sentences, explain:
1. Which required skills they already cover well.
2. Which required skills are missing or weak (the "skill gap").
3. Whether these gaps are easily trainable on the job or a serious concern.

Be specific and practical, not generic.
"""


def render():
    page_header("📊", "Skill Gap Analyzer", "Visualize how each candidate maps against required skills")

    jd = st.session_state.job_description
    required = jd["required_skills"]
    candidates = st.session_state.candidates

    cand_names = [c["name"] for c in candidates]
    selected_name = st.selectbox("Select candidate", cand_names)
    candidate = next(c for c in candidates if c["name"] == selected_name)

    cand_skills_lower = {s.lower() for s in candidate["skills"]}
    coverage = [1 if r.lower() in cand_skills_lower else 0 for r in required]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=coverage + [coverage[0]],
            theta=required + [required[0]],
            fill="toself",
            name=candidate["name"],
            line_color="#6C63FF",
            fillcolor="rgba(108,99,255,0.35)",
        )
    )
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1], showticklabels=False),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#211B2E",
        showlegend=False,
        margin=dict(t=30, b=30, l=40, r=40),
        height=420,
    )

    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        have = [r for r, c in zip(required, coverage) if c]
        missing = [r for r, c in zip(required, coverage) if not c]
        st.markdown(f"**✅ Covers ({len(have)}/{len(required)}):**")
        st.write(", ".join(have) if have else "None")
        st.markdown("**❌ Gaps:**")
        st.write(", ".join(missing) if missing else "None — full coverage!")

    if st.button("🧠 Generate AI Skill Gap Narrative"):
        with st.spinner("AI is analyzing skill gaps..."):
            prompt = GAP_PROMPT_TEMPLATE.format(
                required_skills=", ".join(required),
                name=candidate["name"],
                cand_skills=", ".join(candidate["skills"]) if candidate["skills"] else "Unknown",
            )
            explanation = ask_llm(prompt)
        st.session_state.skill_gap_results[candidate["id"]] = explanation

    explanation = st.session_state.skill_gap_results.get(candidate["id"])
    if explanation:
        st.markdown(f'<div class="ai-box">🧠 {explanation}</div>', unsafe_allow_html=True)
