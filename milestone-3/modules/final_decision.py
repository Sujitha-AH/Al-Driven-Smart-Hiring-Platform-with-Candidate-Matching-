"""
modules/final_decision.py — Module: Final Decision
------------------------------------------------------------------
Human-in-the-loop step. Recruiter reviews each candidate's match
score (from Resume Matching AI) and sets the FINAL status —
Shortlisted / Hold / Rejected.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header, status_badge
from utils.session import upsert_candidate

STATUS_OPTIONS = ["Not Reviewed", "Shortlisted", "Hold", "Rejected"]


def render():
    page_header("🏁", "Final Decision", "Review AI match scores and finalize each candidate's status")

    candidates = st.session_state.candidates
    match_results = st.session_state.match_results

    for c in candidates:
        match = match_results.get(c["id"])
        with st.container():
            st.markdown(
                f"""
                <div class="glass-card" style="margin-bottom:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <b>{c['name']}</b>
                            <span style="color:#6B6478;font-size:0.85rem;"> · {c['experience_years']} yrs · {c['education']}</span>
                        </div>
                        {status_badge(c['status'])}
                    </div>
                """,
                unsafe_allow_html=True,
            )
            if match:
                st.markdown(
                    f'<div class="ai-box">🧠 Overall match score: <b>{match["overall_score"]}%</b> — {match["explanation"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.caption("No match score yet — run 'Resume Matching (AI)' first.")

            new_status = st.selectbox(
                "Final status",
                STATUS_OPTIONS,
                index=STATUS_OPTIONS.index(c["status"]),
                key=f"status_{c['id']}",
                label_visibility="collapsed",
            )
            if new_status != c["status"]:
                c["status"] = new_status
                upsert_candidate(c)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    shortlisted = [c["name"] for c in candidates if c["status"] == "Shortlisted"]
    rejected = [c["name"] for c in candidates if c["status"] == "Rejected"]
    hold = [c["name"] for c in candidates if c["status"] == "Hold"]

    col1, col2, col3 = st.columns(3)
    col1.success(f"✅ Shortlisted ({len(shortlisted)})\n\n" + "\n".join(shortlisted) if shortlisted else "✅ Shortlisted (0)")
    col2.warning(f"⏸️ Hold ({len(hold)})\n\n" + "\n".join(hold) if hold else "⏸️ Hold (0)")
    col3.error(f"❌ Rejected ({len(rejected)})\n\n" + "\n".join(rejected) if rejected else "❌ Rejected (0)")
