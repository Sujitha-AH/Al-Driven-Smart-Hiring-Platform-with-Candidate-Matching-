"""
modules/interview_questions.py — Module 9: Interview Question Generator AI
------------------------------------------------------------------
Generates tailored interview questions per candidate: technical
questions probing their strongest skills, and targeted questions
that probe any skill gaps identified earlier.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header
from utils.ollama_client import ask_llm

QUESTION_PROMPT_TEMPLATE = """
You are preparing interview questions for {name}, a candidate for
{job_title}. Required skills for the role: {required_skills}.
Candidate's known skills: {cand_skills}.

Generate:
- 3 technical questions targeting their strongest listed skills
- 2 questions probing any required skills they may be missing
- 1 behavioral/situational question relevant to this role

Format as a numbered markdown list with short section headers
(Technical, Gap-Probing, Behavioral). Keep each question one line.
"""


def render():
    page_header("❓", "Interview Question Generator AI", "Tailored questions per candidate, generated on demand")

    jd = st.session_state.job_description
    candidates = st.session_state.candidates
    names = [c["name"] for c in candidates]
    selected_name = st.selectbox("Select candidate", names)
    candidate = next(c for c in candidates if c["name"] == selected_name)

    if st.button("🧠 Generate Interview Questions"):
        with st.spinner("AI is drafting interview questions..."):
            questions = ask_llm(
                QUESTION_PROMPT_TEMPLATE.format(
                    name=candidate["name"],
                    job_title=jd["title"],
                    required_skills=", ".join(jd["required_skills"]),
                    cand_skills=", ".join(candidate["skills"]) if candidate["skills"] else "Unknown",
                )
            )
        st.session_state.interview_questions[candidate["id"]] = questions

    questions = st.session_state.interview_questions.get(candidate["id"])
    if questions:
        st.markdown(f'<div class="ai-box">{questions}</div>', unsafe_allow_html=True)
    else:
        st.info("Click the button above to generate questions for this candidate.", icon="💡")
