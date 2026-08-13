"""
modules/resume_chat.py — Module: Resume Chat AI
------------------------------------------------------------------
Standalone AI chatbot: the HR user uploads a resume PDF right here
(or picks an existing candidate already in the pipeline) and has a
free-form conversation about it. The resume text is injected as
system context on every turn (simple RAG-lite pattern), so answers
stay grounded in what's actually written in that resume.
------------------------------------------------------------------
"""

import streamlit as st
from utils.styling import page_header
from utils.pdf_parser import extract_text_from_pdf
from utils.ollama_client import ask_llm, is_on_topic

OFF_TOPIC_MESSAGE = (
    "🚫 This assistant only answers questions related to recruitment and "
    "talent management (resumes, candidates, hiring, interviews, skills, "
    "or job descriptions). Please rephrase your question to stay within "
    "that scope."
)

CHAT_SOURCE_KEY = "resume_chat_active_source"   # "upload" or a candidate id
CHAT_TEXT_KEY = "resume_chat_active_text"
CHAT_NAME_KEY = "resume_chat_active_name"


def render():
    page_header("💬", "Resume Chat AI", "Upload any resume and chat with it directly")

    tab_upload, tab_pipeline = st.tabs(["📤 Upload a resume to chat", "📁 Chat with a pipeline candidate"])

    # ---- Option 1: direct upload, no need to go through the full pipeline ----
    with tab_upload:
        uploaded = st.file_uploader("Upload a resume PDF", type=["pdf"], key="chat_pdf_uploader")
        if uploaded is not None:
            if st.button("Load this resume into chat"):
                text = extract_text_from_pdf(uploaded)
                st.session_state[CHAT_SOURCE_KEY] = "upload"
                st.session_state[CHAT_TEXT_KEY] = text
                st.session_state[CHAT_NAME_KEY] = uploaded.name.rsplit(".", 1)[0].replace("_", " ").title()
                st.session_state.chat_history["upload"] = []
                st.success(f"Loaded '{st.session_state[CHAT_NAME_KEY]}' — start chatting below.")
                st.rerun()

    # ---- Option 2: pick a candidate already in the pipeline ----
    with tab_pipeline:
        candidates = st.session_state.candidates
        names = [c["name"] for c in candidates]
        selected_name = st.selectbox("Select candidate", names, key="chat_pipeline_select")
        if st.button("Load this candidate into chat"):
            candidate = next(c for c in candidates if c["name"] == selected_name)
            st.session_state[CHAT_SOURCE_KEY] = candidate["id"]
            st.session_state[CHAT_TEXT_KEY] = candidate["resume_text"]
            st.session_state[CHAT_NAME_KEY] = candidate["name"]
            st.session_state.chat_history.setdefault(candidate["id"], [])
            st.success(f"Loaded '{candidate['name']}' — start chatting below.")
            st.rerun()

    st.markdown("---")

    active_source = st.session_state.get(CHAT_SOURCE_KEY)
    if not active_source:
        st.info("Upload a resume or pick a pipeline candidate above to start chatting.", icon="💡")
        return

    active_name = st.session_state[CHAT_NAME_KEY]
    active_text = st.session_state[CHAT_TEXT_KEY]
    st.markdown(f"#### 🗨️ Chatting about: **{active_name}**")

    history = st.session_state.chat_history.setdefault(active_source, [])

    for turn in history:
        with st.chat_message(turn["role"]):
            st.markdown(turn["content"])

    user_msg = st.chat_input(f"Ask something about {active_name}'s resume...")
    if user_msg:
        history.append({"role": "user", "content": user_msg})
        with st.chat_message("user"):
            st.markdown(user_msg)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                if is_on_topic(user_msg):
                    system_prompt = (
                        "You are an HR assistant answering questions strictly based on "
                        f"this candidate's resume. If the answer isn't in the resume, say so.\n\n"
                        f"Resume:\n{active_text}"
                    )
                    reply = ask_llm(user_msg, system=system_prompt)
                else:
                    reply = OFF_TOPIC_MESSAGE
            st.markdown(reply)
        history.append({"role": "assistant", "content": reply})

    if not history:
        st.caption(
            f"💡 Try asking: \"What is {active_name}'s strongest technical skill?\" "
            f"or \"Does this candidate have leadership experience?\""
        )
