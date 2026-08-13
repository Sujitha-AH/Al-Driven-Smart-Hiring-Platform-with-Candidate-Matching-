"""
utils/ollama_client.py
------------------------------------------------------------------
Central wrapper around the local Ollama (Llama 3.2) model.

Every AI-powered module in this app imports `ask_llm()` or
`ask_llm_json()` from here instead of calling `ollama` directly.
This keeps model name, error handling, and prompt conventions
in ONE place, so swapping models later (e.g. llama3.2 -> llama3.1)
only requires a change in this file.
------------------------------------------------------------------
"""

import json
import ollama
import streamlit as st

MODEL_NAME = "llama3.2"


def is_ollama_available() -> bool:
    """
    Quick health check so the UI can show a friendly banner instead
    of a stack trace if Ollama isn't running locally.
    """
    try:
        ollama.list()
        return True
    except Exception:
        return False


def ask_llm(prompt: str, system: str = None, temperature: float = 0.4) -> str:
    """
    Send a single-turn prompt to the local Llama 3.2 model and
    return plain text. Used for explanations, summaries, generated
    questions, emails, etc.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=messages,
            options={"temperature": temperature},
        )
        return response["message"]["content"].strip()
    except Exception as e:
        # Graceful fallback so the rest of the UI keeps working even
        # if Ollama is not running / model not pulled yet.
        return (
            "⚠️ AI engine unavailable right now (Ollama not reachable). "
            f"Start Ollama and run `ollama pull {MODEL_NAME}`.\n\n"
            f"Technical detail: {e}"
        )


def ask_llm_json(prompt: str, system: str = None) -> dict:
    """
    Ask the model to return STRICT JSON (used for structured resume
    parsing, skill extraction, scoring, etc). Includes a defensive
    parser that strips markdown code fences if the model adds them.
    """
    json_system = (
        (system + "\n\n" if system else "")
        + "You must respond ONLY with valid JSON. No preamble, no "
          "markdown fences, no explanation text outside the JSON object."
    )
    raw = ask_llm(prompt, system=json_system, temperature=0.2)

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1).replace("json", "", 1)

    try:
        return json.loads(cleaned)
    except Exception:
        return {"error": "Could not parse AI response as JSON", "raw": raw}


@st.cache_data(show_spinner=False, ttl=3600)
def cached_ask_llm(prompt: str, system: str = None) -> str:
    """
    Cached variant for expensive/repeated calls (e.g. re-rendering a
    page shouldn't re-hit the model with the same prompt).
    """
    return ask_llm(prompt, system=system)


TOPIC_GUARD_SYSTEM = (
    "You are a strict topic classifier gating access to an HR recruitment "
    "and talent-management assistant. The assistant is ONLY allowed to "
    "discuss: candidate resumes, job descriptions, hiring/recruitment, "
    "interviews, skill gaps, candidate ranking, HR emails, and talent "
    "management.\n\n"
    "Given the user's message, decide if it falls within that scope "
    "(including simple greetings or follow-up questions about the resume "
    "already being discussed). Respond with EXACTLY one word: "
    "YES or NO. No punctuation, no explanation."
)


def is_on_topic(user_message: str) -> bool:
    """
    Cheap classifier call used to gate the chatbot to recruitment/HR
    topics. Returns True if the message is in-scope, False otherwise.
    Fails open (treats as on-topic) if the model can't be reached, so a
    down Ollama server doesn't silently block legitimate questions —
    ask_llm's own error message will surface instead.
    """
    verdict = ask_llm(user_message, system=TOPIC_GUARD_SYSTEM, temperature=0.0)
    verdict_clean = verdict.strip().upper()
    if verdict_clean.startswith("⚠️"):
        # Ollama unreachable — let the normal call path surface the error.
        return True
    return not verdict_clean.startswith("NO")
