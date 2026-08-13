"""
modules/interview_rounds.py — Interview Rounds & Scheduling
------------------------------------------------------------------
Tracks the multi-round interview process for shortlisted candidates:
HR Round -> Technical Round -> Managerial Round, in that order.

Each round is scheduled (date/time/interviewer/mode) and then
resolved with a status (Passed/Failed) and feedback. A round only
unlocks once the previous one is marked Passed. Failing any round
ends the process for that candidate — status is set to Rejected and
later rounds stay locked. Clearing all three rounds surfaces a
banner pointing the recruiter to Onboarding.

Persisted to SQLite (utils/db.py) so scheduling and results survive
an app restart, not just the current session.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header, status_badge
from utils import db
from utils.session import upsert_candidate

ROUND_NAMES = db.INTERVIEW_ROUND_NAMES  # ["HR Round", "Technical Round", "Managerial Round"]
ROUND_ICONS = {"HR Round": "🧑‍💼", "Technical Round": "💻", "Managerial Round": "🧭"}
RESULT_OPTIONS = ["Not Scheduled", "Scheduled", "Passed", "Failed"]


def _get_round(candidate_id, round_name):
    return st.session_state.interview_rounds.get(candidate_id, {}).get(
        round_name, {"date": "", "time": "", "interviewer": "", "mode": "Online",
                     "status": "Not Scheduled", "feedback": ""}
    )


def _round_unlocked(candidate_id, round_index):
    """Round 0 (HR Round) is always unlocked. Others need the previous round Passed."""
    if round_index == 0:
        return True
    prev_round = ROUND_NAMES[round_index - 1]
    return _get_round(candidate_id, prev_round)["status"] == "Passed"


def render():
    page_header("🗓️", "Interview Rounds & Scheduling", "HR Round → Technical Round → Managerial Round, tracked per candidate")

    candidates = [c for c in st.session_state.candidates if c["status"] == "Shortlisted"]
    if not candidates:
        st.warning(
            "No candidates are marked 'Shortlisted' yet. Go to 'Final Decision' and shortlist "
            "at least one candidate before scheduling interview rounds.",
            icon="⚠️",
        )
        return

    names = [c["name"] for c in candidates]
    selected_name = st.selectbox("Select candidate", names)
    candidate = next(c for c in candidates if c["name"] == selected_name)
    cand_id = candidate["id"]

    st.markdown(
        f'<div class="glass-card" style="margin-bottom:16px;">'
        f'<b>{candidate["name"]}</b> &nbsp;·&nbsp; {candidate["experience_years"]} yrs &nbsp;·&nbsp; '
        f'{candidate["education"]} &nbsp;&nbsp;{status_badge(candidate["status"])}</div>',
        unsafe_allow_html=True,
    )

    for i, round_name in enumerate(ROUND_NAMES):
        unlocked = _round_unlocked(cand_id, i)
        data = _get_round(cand_id, round_name)

        with st.expander(f"{ROUND_ICONS[round_name]}  {round_name} — {data['status']}", expanded=unlocked and data["status"] not in ("Passed", "Failed")):
            if not unlocked:
                st.info("Locked — the candidate must **Pass** the previous round first.", icon="🔒")
                continue

            col1, col2 = st.columns(2)
            with col1:
                date = st.text_input("Interview date", value=data["date"], placeholder="e.g. 2026-08-20", key=f"date_{cand_id}_{round_name}")
                time = st.text_input("Interview time", value=data["time"], placeholder="e.g. 3:00 PM", key=f"time_{cand_id}_{round_name}")
            with col2:
                interviewer = st.text_input("Interviewer", value=data["interviewer"], key=f"interviewer_{cand_id}_{round_name}")
                mode = st.selectbox("Mode", ["Online", "Offline"], index=["Online", "Offline"].index(data["mode"]) if data["mode"] in ["Online", "Offline"] else 0, key=f"mode_{cand_id}_{round_name}")

            feedback = st.text_area("Interviewer feedback", value=data["feedback"], key=f"feedback_{cand_id}_{round_name}", height=90)
            result = st.selectbox(
                "Result", RESULT_OPTIONS,
                index=RESULT_OPTIONS.index(data["status"]) if data["status"] in RESULT_OPTIONS else 0,
                key=f"result_{cand_id}_{round_name}",
            )

            if st.button(f"💾 Save {round_name}", key=f"save_{cand_id}_{round_name}"):
                new_data = {"date": date, "time": time, "interviewer": interviewer, "mode": mode, "status": result, "feedback": feedback}
                db.save_interview_round(cand_id, round_name, new_data)
                st.session_state.interview_rounds.setdefault(cand_id, {})[round_name] = new_data

                if result == "Failed":
                    candidate["status"] = "Rejected"
                    upsert_candidate(candidate)
                    st.warning(f"{candidate['name']} did not clear {round_name} — recruitment process ended and status set to Rejected.", icon="⚠️")
                else:
                    st.success(f"{round_name} saved.")
                st.rerun()

    all_passed = all(_get_round(cand_id, r)["status"] == "Passed" for r in ROUND_NAMES)
    if all_passed:
        st.success(
            f"✅ {candidate['name']} has cleared all interview rounds — head to "
            "**Onboarding & Employee Conversion** to bring them on board.",
            icon="🎉",
        )
