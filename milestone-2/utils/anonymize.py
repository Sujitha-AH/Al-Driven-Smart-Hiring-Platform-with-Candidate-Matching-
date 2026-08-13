"""
utils/anonymize.py
------------------------------------------------------------------
Heuristic (regex-based) redaction used by the Bias & DEI Scanner's
"Anonymize Profiles" toggle. Strips or masks signals that can
trigger unconscious bias — name, email, phone, graduation years,
gendered pronouns, and common city names — before a candidate's
data is sent to the Resume Matching AI.

NOTE: This is a practical heuristic for a demo/enterprise-proof-of-
concept, not a certified NER/anonymization pipeline. It's transparent
about that limitation in the UI (see modules/bias_dei_scanner.py).
------------------------------------------------------------------
"""

import re
import copy

EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s]{8,}\d)")
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")

# Common pronoun set -> neutral replacement (case preserved on first letter)
PRONOUN_MAP = {
    "he": "they", "she": "they",
    "him": "them", "her": "their",
    "his": "their", "hers": "theirs",
    "himself": "themself", "herself": "themself",
    "mr": "Mx", "mr.": "Mx.", "mrs": "Mx", "mrs.": "Mx.",
    "ms": "Mx", "ms.": "Mx.", "miss": "Mx",
}

# Small gazetteer — extend as needed. Redacting location reduces
# geographic/regional bias in review.
COMMON_LOCATIONS = [
    "Chennai", "Mumbai", "Delhi", "Bangalore", "Bengaluru", "Hyderabad",
    "Pune", "Kolkata", "Coimbatore", "Madurai", "Trichy", "Trichy Tamil Nadu",
    "Noida", "Gurgaon", "Gurugram", "Ahmedabad", "Jaipur", "Kochi", "Chandigarh",
]


def _redact_pronouns(text: str) -> str:
    def repl(match):
        word = match.group(0)
        lower = word.lower()
        replacement = PRONOUN_MAP.get(lower)
        if not replacement:
            return word
        return replacement.capitalize() if word[0].isupper() else replacement

    pattern = r"\b(" + "|".join(re.escape(k) for k in PRONOUN_MAP.keys()) + r")\b"
    return re.sub(pattern, repl, text, flags=re.IGNORECASE)


def anonymize_text(text: str, candidate_name: str = None) -> str:
    """
    Returns a de-identified copy of resume text:
    - candidate's own name -> [CANDIDATE]
    - emails / phone numbers -> [REDACTED]
    - 4-digit years (likely grad years) -> [YEAR]
    - gendered pronouns/honorifics -> neutral
    - known city names -> [LOCATION]
    """
    result = text

    if candidate_name:
        for part in candidate_name.split():
            if len(part) > 1:
                result = re.sub(re.escape(part), "[CANDIDATE]", result, flags=re.IGNORECASE)

    result = EMAIL_RE.sub("[REDACTED]", result)
    result = PHONE_RE.sub("[REDACTED]", result)
    result = YEAR_RE.sub("[YEAR]", result)
    result = _redact_pronouns(result)

    for loc in COMMON_LOCATIONS:
        result = re.sub(re.escape(loc), "[LOCATION]", result, flags=re.IGNORECASE)

    return result


def anonymize_candidate(candidate: dict) -> dict:
    """
    Returns a de-identified COPY of a candidate record for blind
    review. Does not mutate the original — original data is kept
    for the recruiter's own records, only the AI-facing copy is
    scrubbed.
    """
    anon = copy.deepcopy(candidate)
    short_id = candidate["id"][-3:]
    anon["name"] = f"Candidate-{short_id}"
    anon["email"] = "[REDACTED]"
    anon["education"] = YEAR_RE.sub("[YEAR]", candidate.get("education", ""))
    for loc in COMMON_LOCATIONS:
        anon["education"] = re.sub(re.escape(loc), "[LOCATION]", anon["education"], flags=re.IGNORECASE)
    anon["resume_text"] = anonymize_text(candidate["resume_text"], candidate_name=candidate["name"])
    return anon
