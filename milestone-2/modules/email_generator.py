"""
modules/email_generator.py — Module 12: AI Email Generator
------------------------------------------------------------------
Drafts candidate-facing emails (interview invite, rejection, offer,
on-hold note) personalized with candidate name, role, and — where
relevant — AI-generated tone appropriate to the outcome.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header
from utils.ollama_client import ask_llm

EMAIL_PROMPT_TEMPLATE = """
Write a professional recruitment email for the following scenario.

Email type: {email_type}
Candidate name: {name}
Job title: {job_title}
Company name: {company}
Extra context: {context}

Keep it warm but professional, concise (under 150 words), and include
a clear subject line at the very top formatted as "Subject: ...".
"""

EMAIL_TYPES = [
    "Interview Invitation",
    "Offer Letter",
    "On-Hold Notification",
    "Rejection (Encouraging)",
]


def render():
    page_header("✉️", "AI Email Generator", "Draft candidate communications in one click")

    candidates = st.session_state.candidates
    names = [c["name"] for c in candidates]

    col1, col2 = st.columns(2)
    with col1:
        selected_name = st.selectbox("Candidate", names)
    with col2:
        email_type = st.selectbox("Email type", EMAIL_TYPES)

    company = st.text_input("Company name", value="Acme Technologies")
    context = st.text_input(
        "Extra context (optional)",
        placeholder="e.g. interview scheduled for July 20th, 10 AM, virtual",
    )

    candidate = next(c for c in candidates if c["name"] == selected_name)

    if st.button("🧠 Generate Email"):
        with st.spinner("AI is drafting the email..."):
            email_text = ask_llm(
                EMAIL_PROMPT_TEMPLATE.format(
                    email_type=email_type,
                    name=candidate["name"],
                    job_title=st.session_state.job_description["title"],
                    company=company,
                    context=context or "None",
                )
            )
        st.session_state.generated_emails[(candidate["id"], email_type)] = email_text

    email_text = st.session_state.generated_emails.get((candidate["id"], email_type))
    if email_text:
        st.markdown(f'<div class="ai-box" style="white-space:pre-wrap;">{email_text}</div>', unsafe_allow_html=True)
        st.download_button(
            "⬇️ Download as .txt",
            data=email_text,
            file_name=f"{candidate['name'].replace(' ', '_')}_{email_type.replace(' ', '_')}.txt",
        )
