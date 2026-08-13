"""
modules/job_description.py — Job Description & Bias/DEI Audit
------------------------------------------------------------------
Combines what used to be two separate pages:
  - Job Description editing (define the role, AI skill extraction)
  - Bias & DEI Blind Spot Scanner (Phase A: audit JD language,
    Phase B: anonymized candidate review toggle)

Organized as three tabs on one page so the recruiter can define the
role AND audit it for inclusive language in one place, before ever
touching a resume.
------------------------------------------------------------------
"""

import re
import streamlit as st
from utils.styling import page_header
from utils.ollama_client import ask_llm_json
from utils.anonymize import anonymize_candidate
from utils import db

# ---------------------------------------------------------------
# Bias scan prompt + helpers (formerly modules/bias_dei_scanner.py)
# ---------------------------------------------------------------
BIAS_SCAN_PROMPT = """
You are a DEI (Diversity, Equity & Inclusion) compliance reviewer for
job postings. Read the job description below and identify phrases
that could discourage diverse applicants — gender-coded words
(e.g. "rockstar", "ninja", "dominant"), ageist phrasing (e.g. "digital
native", "young and energetic"), or unnecessarily aggressive/exclusionary
tone (e.g. "hyper-aggressive timelines", "work hard play hard").

Job Description:
\"\"\"{description}\"\"\"

Return STRICT JSON in this exact shape:
{{
  "flagged_phrases": [
    {{"phrase": "<exact phrase from the text>", "category": "<Gendered|Ageist|Aggressive|Exclusionary>", "why": "<one sentence>", "suggestion": "<neutral replacement phrase>"}}
  ],
  "rewritten_description": "<full job description rewritten in neutral, inclusive language, same length/detail as original>",
  "inclusivity_score": <int 0-100, how inclusive the ORIGINAL text is>
}}

If nothing is flagged, return an empty flagged_phrases list and a high inclusivity_score.
"""

CATEGORY_BADGE = {
    "Gendered": "badge-amber",
    "Ageist": "badge-red",
    "Aggressive": "badge-violet",
    "Exclusionary": "badge-red",
}


def _highlight_phrases(text: str, flagged: list) -> str:
    highlighted = text
    for item in flagged:
        phrase = item.get("phrase", "")
        if not phrase:
            continue
        pattern = re.escape(phrase)
        highlighted = re.sub(
            pattern,
            f'<mark style="background:#FBEBD8; padding:1px 4px; border-radius:4px;">{phrase}</mark>',
            highlighted,
            flags=re.IGNORECASE,
        )
    return highlighted


def render():
    page_header("📄", "Job Description & Bias/DEI Audit", "Define the role, then audit it for inclusive language")

    tab_jd, tab_audit, tab_blind = st.tabs(
        ["📝 Job Description", "🔍 Bias Audit (Phase A)", "🕶️ Anonymized Review (Phase B)"]
    )

    # ================= TAB 1: Job Description =================
    with tab_jd:
        jd = st.session_state.job_description

        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Job Title", value=jd["title"])
            department = st.text_input("Department", value=jd["department"])
        with col2:
            location = st.text_input("Location", value=jd["location"])
            experience = st.text_input("Experience Required", value=jd["experience_required"])

        description = st.text_area("Job Description", value=jd["description"], height=160)

        st.markdown("##### Required Skills")
        st.write(", ".join(jd["required_skills"]))

        c1, c2 = st.columns([1, 1])
        with c1:
            if st.button("💾 Save Job Description"):
                st.session_state.job_description.update(
                    {
                        "title": title,
                        "department": department,
                        "location": location,
                        "experience_required": experience,
                        "description": description,
                    }
                )
                db.save_job(st.session_state.job_description)
                st.success("Job description saved.")

        with c2:
            if st.button("✨ Re-extract Required Skills with AI"):
                with st.spinner("AI is reading the job description..."):
                    prompt = (
                        "Extract a concise list of the key technical and soft skills "
                        "required for this job. Return JSON like "
                        '{"skills": ["skill1", "skill2", ...]}.\n\n'
                        f"Job Title: {title}\nDescription: {description}"
                    )
                    result = ask_llm_json(prompt)
                skills = result.get("skills")
                if skills:
                    st.session_state.job_description["required_skills"] = skills
                    db.save_job(st.session_state.job_description)
                    st.success("Required skills updated by AI.")
                    st.rerun()
                else:
                    st.error(f"AI could not extract skills. {result.get('raw', '')}")

        st.markdown("---")
        st.caption(
            "This job description feeds every AI module downstream: Resume "
            "Matching, Skill Gap Analysis, Ranking, and Interview Question "
            "Generation all reference the required skills saved here."
        )

    # ================= TAB 2: Bias Audit (Phase A) =================
    with tab_audit:
        jd = st.session_state.job_description
        st.caption(
            "Scans the saved Job Description for gender-coded, ageist, or "
            "exclusionary language and suggests an inclusive rewrite."
        )

        if st.button("🔍 Scan Job Description for Bias"):
            with st.spinner("AI is auditing the job description..."):
                result = ask_llm_json(BIAS_SCAN_PROMPT.format(description=jd["description"]))
            if "error" not in result:
                st.session_state.bias_scan_result = result
            else:
                st.error("AI could not complete the scan. Try again.")

        result = st.session_state.get("bias_scan_result")
        if result:
            score = result.get("inclusivity_score", 0)
            flagged = result.get("flagged_phrases", [])

            badge_class = "badge-green" if score >= 75 else ("badge-amber" if score >= 50 else "badge-red")
            st.markdown(
                f'<span class="badge {badge_class}">Inclusivity Score: {score}/100</span>'
                f'&nbsp;&nbsp;<span class="badge badge-violet">{len(flagged)} phrase(s) flagged</span>',
                unsafe_allow_html=True,
            )
            st.write("")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("##### Original (flagged phrases highlighted)")
                st.markdown(
                    f'<div class="glass-card">{_highlight_phrases(jd["description"], flagged)}</div>',
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown("##### AI-Rewritten Inclusive Version")
                st.markdown(
                    f'<div class="ai-box">{result.get("rewritten_description", "")}</div>',
                    unsafe_allow_html=True,
                )

            if flagged:
                st.markdown("##### Flagged Phrases — Detail")
                for item in flagged:
                    badge = CATEGORY_BADGE.get(item.get("category"), "badge-violet")
                    st.markdown(
                        f"""
                        <div class="glass-card" style="margin-bottom:8px;">
                            <span class="badge {badge}">{item.get('category')}</span>
                            &nbsp;<b>"{item.get('phrase')}"</b><br>
                            <span style="color:#6B6478;font-size:0.88rem;">{item.get('why')}</span><br>
                            <span style="font-size:0.9rem;">✅ Suggested: <i>{item.get('suggestion')}</i></span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            if st.button("✅ Apply Inclusive Rewrite to Job Description"):
                st.session_state.job_description["description"] = result.get("rewritten_description", jd["description"])
                db.save_job(st.session_state.job_description)
                st.success("Job description updated with the inclusive rewrite.")
                st.rerun()
        else:
            st.info("Click 'Scan Job Description for Bias' to run the audit.", icon="💡")

    # ================= TAB 3: Anonymized Review (Phase B) =================
    with tab_blind:
        st.caption(
            "When ON, Resume Matching AI scores candidates using a "
            "de-identified copy of their profile — name, email, graduation "
            "year, gendered pronouns, and city are stripped before the AI "
            "sees it, so scoring is based on skills and experience only."
        )

        current = st.session_state.get("dei_anonymize", False)
        toggled = st.toggle("🕶️ Anonymize candidate profiles before AI evaluation", value=current)
        if toggled != current:
            st.session_state.dei_anonymize = toggled
            st.rerun()

        if st.session_state.get("dei_anonymize"):
            st.success("Anonymized Review is ON — Resume Matching AI will use blind profiles.", icon="🕶️")
        else:
            st.warning("Anonymized Review is OFF — Resume Matching AI sees full candidate identity.", icon="⚠️")

        st.markdown("---")
        st.markdown("##### Preview: what the AI sees per candidate")
        candidates = st.session_state.candidates
        names = [c["name"] for c in candidates]
        selected_name = st.selectbox("Preview candidate", names)
        candidate = next(c for c in candidates if c["name"] == selected_name)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Original profile**")
            st.markdown(
                f'<div class="glass-card"><b>{candidate["name"]}</b><br>{candidate["email"]}<br>'
                f'{candidate["education"]}<br><br>{candidate["resume_text"]}</div>',
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown("**Anonymized profile (what AI would see)**")
            anon = anonymize_candidate(candidate)
            st.markdown(
                f'<div class="ai-box"><b>{anon["name"]}</b><br>{anon["email"]}<br>'
                f'{anon["education"]}<br><br>{anon["resume_text"]}</div>',
                unsafe_allow_html=True,
            )

        st.caption(
            "Note: this uses rule-based redaction (regex), not a certified "
            "NER model — good enough to demonstrate the concept, but a "
            "production system would use a dedicated PII-detection model."
        )
