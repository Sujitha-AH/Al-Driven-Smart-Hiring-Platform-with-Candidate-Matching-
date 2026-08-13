"""
utils/session.py
------------------------------------------------------------------
Single source of truth for st.session_state initialization. Every
module reads/writes candidates, job description, and workflow
progress through these shared keys — this is what makes the app
feel like one connected pipeline instead of disconnected demos.

Persistence: jobs, candidates, interview rounds, onboarding records,
and employees are backed by SQLite (utils/db.py). On first run in a
session, this file loads whatever's already in the database; if the
database is empty (first-ever run), it seeds sample data and writes
it through to SQLite so it's there next time the app starts.
------------------------------------------------------------------
"""

import copy
import streamlit as st
from utils.dummy_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_CANDIDATES
from utils import db

WORKFLOW_STEPS = [
    "HR Dashboard",
    "Job Description & Bias Audit",
    "Upload & Parse Resumes (AI)",
    "Resume Matching (AI)",
    "Skill Gap Analyzer",
    "Candidate Ranking (AI)",
    "Interview Assistance & Screening (AI)",
    "Interview Rounds & Scheduling",
    "Resume Chat (AI)",
    "Email Generator (AI)",
    "Analytics Dashboard",
    "Final Decision",
    "Onboarding & Employee Conversion",
    "Talent Management",
]


def init_session_state():
    if "initialized" in st.session_state:
        return

    st.session_state.initialized = True

    # ---- Job description: load from DB, or seed on first-ever run ----
    job = db.load_job()
    if job is None:
        job = copy.deepcopy(SAMPLE_JOB_DESCRIPTION)
        db.save_job(job)
    st.session_state.job_description = job

    # ---- Candidates: load from DB, or seed on first-ever run ----
    candidates = db.load_candidates()
    if not candidates:
        candidates = copy.deepcopy(SAMPLE_CANDIDATES)
        for c in candidates:
            db.save_candidate(c)
    st.session_state.candidates = candidates
    st.session_state.active_candidate_id = candidates[0]["id"]
    st.session_state.current_page = "HR Dashboard"

    # ---- Interview rounds, onboarding, employees: load from DB ----
    st.session_state.interview_rounds = db.load_all_interview_rounds()
    st.session_state.onboarding_records = db.load_all_onboarding()
    st.session_state.employees = db.load_employees()

    # Per-candidate AI outputs, keyed by candidate id, populated as
    # the recruiter walks through the pipeline. These are session-only
    # (not persisted) — re-generating them is cheap and they're
    # derived from the persisted data above.
    st.session_state.parsed_profiles = {}     # resume_intake.py output
    st.session_state.match_results = {}       # resume_matching.py output
    st.session_state.skill_gap_results = {}   # skill_gap.py output
    st.session_state.rankings = []            # candidate_ranking.py output
    st.session_state.interview_questions = {} # interview_questions.py output
    st.session_state.interview_sim_history = {}  # AI Interview Simulation chat, keyed by candidate id
    st.session_state.voice_screening_results = {}  # Voice Screening preliminary assessments, keyed by candidate id
    st.session_state.chat_history = {}        # resume_chat.py output, keyed by candidate id or "upload"
    st.session_state.generated_emails = {}    # email_generator.py output

    # Bias & DEI Scanner state
    st.session_state.dei_anonymize = False     # Phase B toggle
    st.session_state.bias_scan_result = None   # Phase A last scan result

    # Talent Management state (AI-generated plans — session-only)
    st.session_state.onboarding_plans = {}     # talent_management.py — AI 30-60-90 plan text
    st.session_state.skill_dev_plans = {}      # talent_management.py — skill development
    st.session_state.career_paths = {}         # talent_management.py — career growth


def get_candidate(cand_id: str) -> dict:
    for c in st.session_state.candidates:
        if c["id"] == cand_id:
            return c
    return None


def upsert_candidate(candidate: dict):
    for i, c in enumerate(st.session_state.candidates):
        if c["id"] == candidate["id"]:
            st.session_state.candidates[i] = candidate
            db.save_candidate(candidate)
            return
    st.session_state.candidates.append(candidate)
    db.save_candidate(candidate)
