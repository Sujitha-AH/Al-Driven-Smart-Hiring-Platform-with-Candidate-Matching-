"""
modules/candidate_ranking.py — Module 7: Candidate Ranking AI
------------------------------------------------------------------
Ranks all candidates that have been matched (Module 5) and asks
the LLM for a short justification of the overall ranking order —
useful for recruiters to defend ranking decisions to stakeholders.
------------------------------------------------------------------
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.styling import page_header
from utils.ollama_client import ask_llm

RANKING_EXPLAIN_PROMPT = """
You are an AI recruiting assistant. Here is a ranked list of candidates
with their match scores for the role of {job_title}:

{ranking_text}

In 3-4 sentences, explain why the top candidate stands out compared to
the rest, and flag if any lower-ranked candidate is a "dark horse"
worth a second look despite a lower score.
"""


def render():
    page_header("🏆", "Candidate Ranking AI", "Automatically rank matched candidates by overall fit")

    match_results = st.session_state.match_results
    candidates = st.session_state.candidates

    if not match_results:
        st.warning("Run 'Resume Matching AI' first — ranking needs match scores.", icon="⚠️")
        return

    ranked = sorted(
        (c for c in candidates if c["id"] in match_results),
        key=lambda c: match_results[c["id"]]["overall_score"],
        reverse=True,
    )
    st.session_state.rankings = [c["id"] for c in ranked]

    df = pd.DataFrame(
        {
            "Rank": range(1, len(ranked) + 1),
            "Candidate": [c["name"] for c in ranked],
            "Overall Score": [match_results[c["id"]]["overall_score"] for c in ranked],
            "Skill Match": [match_results[c["id"]]["skill_match_score"] for c in ranked],
            "Experience Match": [match_results[c["id"]]["experience_match_score"] for c in ranked],
        }
    )

    col1, col2 = st.columns([1, 1.2])
    with col1:
        st.dataframe(df, use_container_width=True, hide_index=True)
    with col2:
        fig = px.bar(
            df, x="Overall Score", y="Candidate", orientation="h",
            color="Overall Score", color_continuous_scale=["#FF5252", "#FFC107", "#00D4B4"],
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#211B2E", yaxis={"categoryorder": "total ascending"},
            margin=dict(t=10, b=10, l=10, r=10), height=320,
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    if st.button("🧠 Generate AI Ranking Explanation"):
        ranking_text = "\n".join(
            f"{i+1}. {row.Candidate} — {row['Overall Score']}%" for i, row in df.iterrows()
        )
        with st.spinner("AI is analyzing the ranking..."):
            explanation = ask_llm(
                RANKING_EXPLAIN_PROMPT.format(
                    job_title=st.session_state.job_description["title"],
                    ranking_text=ranking_text,
                )
            )
        st.markdown(f'<div class="ai-box">🧠 {explanation}</div>', unsafe_allow_html=True)
