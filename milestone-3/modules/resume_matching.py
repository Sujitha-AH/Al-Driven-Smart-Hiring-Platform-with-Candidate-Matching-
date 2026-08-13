"""
modules/resume_matching.py — Module 5: Resume Matching AI
------------------------------------------------------------------
Compares each candidate profile against the saved Job Description
and asks Llama 3.2 to produce an overall match score (0-100) plus
a human-readable explanation — not just a number.
------------------------------------------------------------------
"""

import streamlit as st
import plotly.graph_objects as go
from utils.styling import page_header
from utils.ollama_client import ask_llm_json
from utils.anonymize import anonymize_candidate

MATCH_PROMPT_TEMPLATE = """
You are an AI recruiting assistant scoring candidate fit for a role.

Job Title: {job_title}
Required Skills: {required_skills}
Job Description: {job_desc}

Candidate Name: {name}
Candidate Skills: {cand_skills}
Candidate Experience: {experience} years
Candidate Summary: {resume_text}

Score this candidate's fit for the role from 0-100 (overall_score).
Also return skill_match_score (0-100, how many required skills they cover)
and experience_match_score (0-100, how well experience aligns).
Give a 2-3 sentence explanation referencing SPECIFIC skills/experience,
not just the number.

Return STRICT JSON:
{{
  "overall_score": <int>,
  "skill_match_score": <int>,
  "experience_match_score": <int>,
  "explanation": "<text>"
}}
"""


def render():
    page_header("🎯", "Resume Matching AI", "Score each candidate against the active job description")

    jd = st.session_state.job_description
    candidates = st.session_state.candidates
    anonymize_on = st.session_state.get("dei_anonymize", False)

    if anonymize_on:
        st.markdown(
            '<span class="badge badge-violet">🕶️ Anonymized Review Mode ON — scoring blind profiles</span>',
            unsafe_allow_html=True,
        )
        st.write("")

    if st.button("⚙️ Run AI Matching for All Candidates"):
        bar = st.progress(0, text="Starting...")
        for i, c in enumerate(candidates):
            # If DEI anonymization is enabled, the AI only ever sees a
            # de-identified copy — original candidate record is untouched.
            eval_candidate = anonymize_candidate(c) if anonymize_on else c
            bar.progress((i + 1) / len(candidates), text=f"Matching {eval_candidate['name']}...")
            prompt = MATCH_PROMPT_TEMPLATE.format(
                job_title=jd["title"],
                required_skills=", ".join(jd["required_skills"]),
                job_desc=jd["description"],
                name=eval_candidate["name"],
                cand_skills=", ".join(c["skills"]) if c["skills"] else "Unknown",
                experience=c["experience_years"] if c["experience_years"] is not None else "Unknown",
                resume_text=eval_candidate["resume_text"],
            )
            result = ask_llm_json(prompt)
            if "error" not in result:
                st.session_state.match_results[c["id"]] = result
        bar.empty()
        st.success("Matching complete.")
        st.rerun()

    st.markdown("---")

    if not st.session_state.match_results:
        st.info("Run AI matching above to see scores and explanations.", icon="💡")
        return

    for c in candidates:
        result = st.session_state.match_results.get(c["id"])
        with st.expander(f"{c['name']} — {(str(result['overall_score']) + '%') if result else 'Not matched'}"):
            if not result:
                st.caption("Not matched yet.")
                continue

            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=result["overall_score"],
                    title={"text": "Overall Match"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#6C63FF"},
                        "steps": [
                            {"range": [0, 40], "color": "#3a1f1f"},
                            {"range": [40, 70], "color": "#3a341f"},
                            {"range": [70, 100], "color": "#1f3a35"},
                        ],
                    },
                )
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", font_color="#211B2E",
                height=220, margin=dict(t=30, b=10, l=20, r=20),
            )
            col1, col2 = st.columns([1, 1.4])
            with col1:
                st.plotly_chart(fig, use_container_width=True)
            with col2:
                st.write(f"**Skill Match:** {result['skill_match_score']}%")
                st.write(f"**Experience Match:** {result['experience_match_score']}%")
                st.markdown(f'<div class="ai-box">🧠 {result["explanation"]}</div>', unsafe_allow_html=True)
