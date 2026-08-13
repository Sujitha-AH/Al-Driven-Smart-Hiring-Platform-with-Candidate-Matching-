"""
modules/resume_intake.py — Upload & Parse Resumes (AI)
------------------------------------------------------------------
Combines what used to be two separate pages:
  - Upload Candidate Resume(s): add PDF resumes or use the sample pool
  - AI Resume Parsing: Llama 3.2 extracts structured profiles

One page, two clear steps top to bottom — upload first, then parse.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header
from utils.pdf_parser import extract_resume_text
from utils.ollama_client import ask_llm_json
from utils.session import upsert_candidate

PARSE_PROMPT_TEMPLATE = """
You are an HR resume-parsing assistant. Read the resume text below and
extract a structured profile. Return STRICT JSON with this exact shape:

{{
  "skills": ["skill1", "skill2", ...],
  "experience_years": <number>,
  "education": "<highest degree, institution>",
  "certifications": ["certification1", "certification2", ...],
  "projects": ["short project description 1", "short project description 2", ...],
  "summary": "<2-sentence professional summary>"
}}

If a field isn't mentioned in the resume, return an empty list (for
skills/certifications/projects) or an empty string (for education/summary)
rather than inventing information.

Resume text:
\"\"\"{resume_text}\"\"\"
"""


def render():
    page_header("📤", "Upload & Parse Resumes (AI)", "Add resumes, then let Llama 3.2 extract structured profiles")

    candidates = st.session_state.candidates

    # ================= STEP 1: Upload =================
    st.markdown("### Step 1 — Upload Resumes")
    st.caption(f"Currently in pipeline: **{len(candidates)} candidates** (sample data + any PDFs you upload).")

    uploaded_files = st.file_uploader(
        "Upload resumes (PDF or DOCX)", type=["pdf", "docx"], accept_multiple_files=True
    )

    if uploaded_files:
        if st.button(f"➕ Add {len(uploaded_files)} resume(s) to pipeline"):
            added = 0
            for f in uploaded_files:
                text = extract_resume_text(f)
                new_id = f"CAND-{len(st.session_state.candidates) + 1:03d}"
                candidate = {
                    "id": new_id,
                    "name": f.name.rsplit(".", 1)[0].replace("_", " ").title(),
                    "email": "unknown@example.com",
                    "experience_years": None,
                    "education": "Unknown",
                    "skills": [],
                    "certifications": [],
                    "projects": [],
                    "resume_text": text,
                    "status": "Not Reviewed",
                }
                upsert_candidate(candidate)
                added += 1
            st.success(f"Added {added} resume(s). Scroll down to parse them with AI.")
            st.rerun()

    with st.expander(f"📁 View current candidate pool ({len(candidates)})"):
        for c in candidates:
            st.write(f"**{c['name']}** ({c['id']}) — {c['email']}")

    st.markdown("---")

    # ================= STEP 2: AI Parsing =================
    st.markdown("### Step 2 — AI Resume Parsing")
    progress = len(st.session_state.parsed_profiles) / max(len(candidates), 1)
    st.progress(progress, text=f"{len(st.session_state.parsed_profiles)}/{len(candidates)} resumes parsed")

    if st.button("⚙️ Parse All Resumes with AI"):
        bar = st.progress(0, text="Starting...")
        for i, c in enumerate(candidates):
            bar.progress((i + 1) / len(candidates), text=f"Parsing {c['name']}...")
            prompt = PARSE_PROMPT_TEMPLATE.format(resume_text=c["resume_text"])
            result = ask_llm_json(prompt)
            if "error" not in result:
                c["skills"] = result.get("skills", c["skills"])
                c["experience_years"] = result.get("experience_years", c["experience_years"])
                c["education"] = result.get("education", c["education"])
                c["certifications"] = result.get("certifications", c.get("certifications", []))
                c["projects"] = result.get("projects", c.get("projects", []))
                st.session_state.parsed_profiles[c["id"]] = result
                upsert_candidate(c)
        bar.empty()
        st.success("All resumes parsed.")
        st.rerun()

    for c in candidates:
        parsed = st.session_state.parsed_profiles.get(c["id"])
        with st.expander(f"{c['name']} — {'✅ Parsed' if parsed else '⏳ Not parsed yet'}"):
            if parsed:
                st.markdown(f'<div class="ai-box">{parsed.get("summary", "")}</div>', unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Experience:** {parsed.get('experience_years')} years")
                    st.write(f"**Education:** {parsed.get('education')}")
                with col2:
                    st.write("**Skills:**")
                    st.write(", ".join(parsed.get("skills", [])) or "—")
                    st.write("**Certifications:**")
                    st.write(", ".join(parsed.get("certifications", [])) or "—")
                col3, = st.columns(1)
                with col3:
                    st.write("**Projects:**")
                    projects = parsed.get("projects", [])
                    if projects:
                        for p in projects:
                            st.write(f"- {p}")
                    else:
                        st.write("—")
            else:
                st.caption("Run AI parsing above to extract structured details for this candidate.")
