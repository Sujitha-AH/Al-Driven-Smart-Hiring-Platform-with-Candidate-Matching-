"""
modules/onboarding.py — Onboarding & Employee Conversion
------------------------------------------------------------------
The bridge between Recruitment and Talent Management. Once a
candidate has cleared all interview rounds (see interview_rounds.py),
HR verifies their documents, sets joining details, finalizes the
offer, and converts them into an Employee — at which point their
status flips from "Shortlisted" to "Employee" and they show up in
Talent Management and the employee list here.

Document verification uses a fixed demo checklist (no real file
storage) — this is a project simulation, not a document management
system.
------------------------------------------------------------------
"""

import streamlit as st
from datetime import date
from utils.styling import page_header
from utils import db

DOCUMENT_CHECKLIST = ["ID Proof", "Educational Certificates", "Experience Letters", "Address Proof"]


def _cleared_all_rounds(candidate_id):
    rounds = st.session_state.interview_rounds.get(candidate_id, {})
    round_names = db.INTERVIEW_ROUND_NAMES
    return len(rounds) == len(round_names) and all(
        rounds.get(r, {}).get("status") == "Passed" for r in round_names
    )


def render():
    page_header("🧾", "Onboarding & Employee Conversion", "Verify documents, finalize the offer, and convert the candidate into an employee")

    shortlisted = [c for c in st.session_state.candidates if c["status"] == "Shortlisted"]
    ready = [c for c in shortlisted if _cleared_all_rounds(c["id"])]

    if not ready:
        st.warning(
            "No shortlisted candidate has cleared all three interview rounds yet. "
            "Complete HR Round → Technical Round → Managerial Round in 'Interview Rounds & Scheduling' first.",
            icon="⚠️",
        )
    else:
        names = [c["name"] for c in ready]
        selected_name = st.selectbox("Select candidate ready for onboarding", names)
        candidate = next(c for c in ready if c["name"] == selected_name)
        cand_id = candidate["id"]
        jd = st.session_state.job_description

        existing = st.session_state.onboarding_records.get(cand_id, {
            "joining_date": "", "manager": "", "designation": jd["title"], "department": jd["department"],
            "docs_verified": False, "offer_finalized": False,
        })

        st.markdown("##### Step 1 — Document Verification (demo checklist)")
        checked = {}
        cols = st.columns(len(DOCUMENT_CHECKLIST))
        for col, doc in zip(cols, DOCUMENT_CHECKLIST):
            with col:
                checked[doc] = st.checkbox(doc, value=existing["docs_verified"], key=f"doc_{cand_id}_{doc}")
        all_docs_checked = all(checked.values())

        st.markdown("##### Step 2 — Joining Details")
        col1, col2 = st.columns(2)
        with col1:
            joining_date = st.date_input("Joining date", value=date.today(), key=f"joindate_{cand_id}")
            manager = st.text_input("Reporting manager", value=existing["manager"], key=f"manager_{cand_id}")
        with col2:
            designation = st.text_input("Designation", value=existing["designation"], key=f"designation_{cand_id}")
            department = st.text_input("Department", value=existing["department"], key=f"department_{cand_id}")

        st.markdown("##### Step 3 — Offer Finalization")
        offer_finalized = st.checkbox("Offer finalized and accepted by candidate", value=existing["offer_finalized"], key=f"offer_{cand_id}")

        if st.button("💾 Save Onboarding Progress", key=f"save_onboard_{cand_id}"):
            data = {
                "joining_date": str(joining_date), "manager": manager, "designation": designation,
                "department": department, "docs_verified": all_docs_checked, "offer_finalized": offer_finalized,
            }
            db.save_onboarding(cand_id, data)
            st.session_state.onboarding_records[cand_id] = data
            st.success("Onboarding progress saved.")
            st.rerun()

        st.markdown("---")
        can_convert = all_docs_checked and offer_finalized
        if not can_convert:
            st.info("Complete document verification and offer finalization before converting to Employee.", icon="💡")

        if st.button("✅ Convert to Employee", disabled=not can_convert, key=f"convert_{cand_id}"):
            data = {
                "joining_date": str(joining_date), "manager": manager, "designation": designation,
                "department": department, "docs_verified": True, "offer_finalized": True,
            }
            db.save_onboarding(cand_id, data)
            st.session_state.onboarding_records[cand_id] = data
            db.convert_to_employee(candidate, data)
            candidate["status"] = "Employee"
            st.session_state.employees = db.load_employees()
            st.success(f"🎉 {candidate['name']} has been converted to an Employee!")
            st.rerun()

    st.markdown("---")
    st.markdown("##### Employees Onboarded So Far")
    employees = st.session_state.employees
    if not employees:
        st.caption("No employees yet — convert a candidate above once they've cleared all rounds.")
    else:
        for e in employees:
            st.markdown(
                f"""
                <div class="glass-card" style="margin-bottom:8px;">
                    <b>{e['name']}</b> — {e['designation']} · {e['department']}<br>
                    <span style="color:#6B6478;font-size:0.85rem;">Joined {e['joining_date']} · Reports to {e['manager'] or 'Unassigned'}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
