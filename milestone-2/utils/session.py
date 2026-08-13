"""
utils/session.py
------------------------------------------------------------------
Single source of truth for st.session_state initialization. Every
module reads/writes candidates, job description, and workflow
progress through these shared keys — this is what makes the app
feel like one connected pipeline instead of 14 disconnected demos.
------------------------------------------------------------------
"""

import copy
import streamlit as st
from utils.dummy_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_CANDIDATES

WORKFLOW_STEPS = [
    "HR Dashboard",
    "Job Description & Bias Audit",
    "Upload & Parse Resumes (AI)",
    "Resume Matching (AI)",
    "Skill Gap Analyzer",
    "Candidate Ranking (AI)",
    "Interview Questions (AI)",
    "Resume Chat (AI)",
    "Email Generator (AI)",
    "Analytics Dashboard",
    "Final Decision",
    "Talent Management",
]


def init_session_state():
    if "initialized" in st.session_state:
        return

    st.session_state.initialized = True
    st.session_state.job_description = copy.deepcopy(SAMPLE_JOB_DESCRIPTION)
    st.session_state.candidates = copy.deepcopy(SAMPLE_CANDIDATES)
    st.session_state.active_candidate_id = SAMPLE_CANDIDATES[0]["id"]
    st.session_state.current_page = "HR Dashboard"

    # Per-candidate AI outputs, keyed by candidate id, populated as
    # the recruiter walks through the pipeline.
    st.session_state.parsed_profiles = {}     # resume_parser.py output
    st.session_state.match_results = {}       # resume_matching.py output
    st.session_state.skill_gap_results = {}   # skill_gap.py output
    st.session_state.rankings = []            # candidate_ranking.py output
    st.session_state.interview_questions = {} # interview_questions.py output
    st.session_state.chat_history = {}        # resume_chat.py output, keyed by candidate id or "upload"
    st.session_state.generated_emails = {}    # email_generator.py output

    # Bias & DEI Scanner state
    st.session_state.dei_anonymize = False     # Phase B toggle
    st.session_state.bias_scan_result = None   # Phase A last scan result

    # Talent Management state
    st.session_state.onboarding_plans = {}     # talent_management.py — onboarding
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
            return
    st.session_state.candidates.append(candidate)
