"""
AI Recruitment & Talent Management Copilot
Frontend-Only Prototype using Streamlit
-------------------------------------------------
Modules:
    1.  HR Dashboard
    2.  Job Description & Bias Audit
    3.  Upload & Parse Resumes (AI)
    4.  Resume Matching (AI)
    5.  Skill Gap Analyzer
    6.  Candidate Ranking (AI)
    7.  Interview Questions (AI)
    8.  Resume Chat (AI)
    9.  Email Generator (AI)
    10. Analytics Dashboard
    11. Final Decision
    12. Talent Management

This is a FRONTEND-ONLY prototype. No real database, backend, or AI model
is used anywhere. All data is mock data. Anything that looks like "AI"
(matching, scoring, ranking, question generation, email drafting, chat
replies) is simulated with deterministic/seeded logic or lookup tables,
purely to demonstrate the UI/UX flow, per the "no backend" milestone
requirement.
"""

import random
import datetime as dt

import pandas as pd
import streamlit as st

# ==================================================================
# Page Configuration
# ==================================================================
st.set_page_config(
    page_title="AI Recruitment & Talent Management Copilot",
    page_icon="✨",
    layout="wide",
)

# ==================================================================
# Theme: "Talent Spotlight" (deep indigo sidebar, warm amber accent)
# ==================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=Inter:wght@400;500;600&display=swap');

:root{
    --ink:#221E33;
    --indigo:#1F1B3A;
    --indigo-soft:#2C2650;
    --amber:#E8A33D;
    --amber-soft:#F7D9A6;
    --coral:#E8604C;
    --green:#3C9A5F;
    --canvas:#FAF9F4;
    --card:#FFFFFF;
    --line:#ECE7DA;
}

html, body, [class*="css"]  { font-family:'Inter', sans-serif; }
h1,h2,h3,h4 { font-family:'Sora', sans-serif !important; color:var(--ink) !important; letter-spacing:-0.01em; }

[data-testid="stAppViewContainer"] > .main { background:var(--canvas); }
[data-testid="stHeader"] { background:rgba(250,249,244,0); }

[data-testid="stSidebar"]{
    background:linear-gradient(180deg,var(--indigo) 0%, var(--indigo-soft) 100%);
}
[data-testid="stSidebar"] * { color:#F1EEFB !important; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3{
    font-family:'Sora', sans-serif !important; color:#FFFFFF !important;
}
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,0.14); }

[data-testid="stSidebar"] div[role="radiogroup"] label{
    background:rgba(255,255,255,0.05);
    border:1px solid rgba(255,255,255,0.10);
    border-radius:10px;
    padding:9px 12px;
    margin-bottom:6px;
    transition:all 0.15s ease;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover{
    background:rgba(232,163,61,0.16);
    border-color:var(--amber);
}

.stButton>button{
    background:var(--amber);
    color:#2A1B00;
    border:none;
    border-radius:10px;
    font-weight:600;
    padding:0.55em 1.4em;
    box-shadow:0 2px 0 rgba(0,0,0,0.08);
    transition:transform 0.1s ease;
}
.stButton>button:hover{ background:#DE9328; transform:translateY(-1px); }

[data-testid="stMetric"]{
    background:var(--card);
    border:1px solid var(--line);
    border-left:4px solid var(--amber);
    border-radius:12px;
    padding:14px 18px;
    box-shadow:0 2px 10px rgba(31,27,58,0.05);
}
[data-testid="stMetricLabel"] { color:#7A7461 !important; font-weight:500; }
[data-testid="stMetricValue"] { color:var(--ink) !important; font-family:'Sora',sans-serif !important; }

[data-testid="stDataFrame"]{
    border:1px solid var(--line);
    border-radius:12px;
    overflow:hidden;
}

.stProgress > div > div > div > div{ background:var(--amber) !important; }

[data-testid="stChatMessage"]{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:14px;
    padding:6px 4px;
    box-shadow:0 2px 8px rgba(31,27,58,0.04);
}

.candidate-card{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:12px;
    padding:16px 20px;
    margin-bottom:14px;
    box-shadow:0 2px 8px rgba(31,27,58,0.05);
}
.candidate-card.shortlisted{
    border-left:5px solid var(--amber);
    background:linear-gradient(90deg, rgba(232,163,61,0.08), var(--card) 12%);
}
.candidate-name{ font-family:'Sora',sans-serif; font-weight:700; font-size:1.05rem; color:var(--ink); }
.candidate-meta{ color:#7A7461; font-size:0.9rem; margin-bottom:8px; }
.badge{
    display:inline-block; padding:3px 10px; border-radius:999px;
    font-size:0.78rem; font-weight:600; margin-top:6px; margin-right:6px;
}
.badge-yes{ background:#FCEBD5; color:#9A5B0A; }
.badge-no{ background:#F3EFE3; color:#8A8371; }
.badge-flag{ background:#FBE1DC; color:#A83A22; }
.badge-ok{ background:#E1F1E6; color:#276B44; }

.hero{
    background:var(--indigo);
    border-radius:16px;
    padding:26px 30px;
    margin-bottom:26px;
    color:#F1EEFB;
}
.hero h1{ color:#FFFFFF !important; margin-bottom:4px; }
.hero p{ color:#C9C3E8; margin:0; font-size:0.98rem; }
.hero .accent{ color:var(--amber); }

.note-box{
    background:#FBF6EA; border:1px solid var(--amber-soft); border-radius:10px;
    padding:10px 14px; font-size:0.85rem; color:#7A5B0F; margin-bottom:16px;
}
</style>
""", unsafe_allow_html=True)

# ==================================================================
# Mock Dataset (no database / backend used anywhere in this prototype)
# ==================================================================
CANDIDATES = [
    {"Name": "Ananya Rao", "Role": "Data Scientist", "Skills": ["Python", "SQL", "Machine Learning", "Statistics"],
     "Experience": 1, "Department": "AI & Analytics", "Email": "ananya.rao@example.com",
     "Source": "LinkedIn", "Status": "Interview", "Applied": "2026-06-02"},
    {"Name": "Rahul Mehta", "Role": "Data Scientist", "Skills": ["Python", "Statistics", "R", "SQL"],
     "Experience": 2, "Department": "AI & Analytics", "Email": "rahul.mehta@example.com",
     "Source": "Referral", "Status": "Screening", "Applied": "2026-06-10"},
    {"Name": "Sneha Iyer", "Role": "Software Engineer", "Skills": ["Python", "Java", "MySQL", "Git"],
     "Experience": 0, "Department": "Engineering", "Email": "sneha.iyer@example.com",
     "Source": "Campus Drive", "Status": "Screening", "Applied": "2026-06-14"},
    {"Name": "Karthik Subramanian", "Role": "Data Scientist", "Skills": ["Python", "TensorFlow", "SQL", "Deep Learning"],
     "Experience": 3, "Department": "AI & Analytics", "Email": "karthik.s@example.com",
     "Source": "Naukri", "Status": "Offer", "Applied": "2026-05-28"},
    {"Name": "Divya Menon", "Role": "Software Engineer", "Skills": ["Java", "Spring Boot", "SQL", "Docker"],
     "Experience": 4, "Department": "Engineering", "Email": "divya.menon@example.com",
     "Source": "LinkedIn", "Status": "Hired", "Applied": "2026-05-10"},
    {"Name": "Arjun Nair", "Role": "HR Executive", "Skills": ["Communication", "Recruitment", "Excel"],
     "Experience": 2, "Department": "Human Resources", "Email": "arjun.nair@example.com",
     "Source": "Referral", "Status": "Interview", "Applied": "2026-06-05"},
    {"Name": "Priya Sharma", "Role": "Software Engineer", "Skills": ["Python", "React", "JavaScript", "Git"],
     "Experience": 5, "Department": "Engineering", "Email": "priya.sharma@example.com",
     "Source": "Campus Drive", "Status": "Hired", "Applied": "2026-04-22"},
    {"Name": "Vikram Das", "Role": "Data Scientist", "Skills": ["Python", "Deep Learning", "SQL", "AWS"],
     "Experience": 5, "Department": "AI & Analytics", "Email": "vikram.das@example.com",
     "Source": "Naukri", "Status": "Rejected", "Applied": "2026-05-15"},
]

JOB_DESCRIPTIONS = {
    "Data Scientist": {
        "required_skills": ["Python", "SQL", "Machine Learning", "Statistics", "Deep Learning"],
        "sample_text": (
            "We are looking for a rockstar Data Scientist who is a coding ninja and can "
            "single-handedly own our ML pipeline. The ideal candidate is young, energetic, "
            "and a native English speaker who can work long hours without complaint. "
            "Must have strong Python, SQL and Machine Learning skills."
        ),
    },
    "Software Engineer": {
        "required_skills": ["Python", "Java", "Git", "SQL", "React"],
        "sample_text": (
            "Seeking a driven Software Engineer to join our fast-paced team. He should be "
            "comfortable with Java, Python, Git and SQL, and able to guide junior guys on "
            "best practices. Recent graduates from top-tier colleges preferred."
        ),
    },
    "HR Executive": {
        "required_skills": ["Communication", "Recruitment", "Excel"],
        "sample_text": (
            "We need a personable HR Executive to manage end-to-end recruitment. Strong "
            "communication and Excel skills required. Open to candidates of all backgrounds "
            "and experience levels."
        ),
    },
}

BIAS_TERMS = {
    "rockstar": "Gendered/exclusionary jargon — prefer 'skilled' or 'strong'",
    "ninja": "Gendered/exclusionary jargon — prefer 'skilled' or 'strong'",
    "young": "Age-biased language — remove age references",
    "he ": "Gendered pronoun — use 'they' or 'the candidate'",
    "he should": "Gendered pronoun — use 'they' or 'the candidate'",
    "guys": "Gendered term — use 'team' or 'colleagues'",
    "native english speaker": "Discriminates on national origin — say 'fluent in English' instead",
    "long hours without complaint": "Signals poor work-life balance / overwork expectation",
    "energetic": "Can proxy for age bias — prefer 'motivated'",
    "top-tier colleges": "Pedigree bias — focus on skills, not college ranking",
}

INTERVIEW_QUESTION_BANK = {
    "Python": ["Explain the difference between a list and a tuple in Python.",
               "How does Python's garbage collector work?",
               "Walk me through how you'd optimize a slow Python script."],
    "SQL": ["Write a query to find the second-highest salary in a table.",
            "Explain the difference between INNER JOIN and LEFT JOIN.",
            "How would you optimize a slow-running SQL query?"],
    "Machine Learning": ["How do you handle overfitting in a model?",
                          "Explain bias-variance tradeoff in your own words.",
                          "Walk me through how you'd evaluate a classification model."],
    "Java": ["Explain the difference between an abstract class and an interface.",
             "How does garbage collection work in the JVM?",
             "Describe a time you optimized a Java application's performance."],
    "React": ["Explain the virtual DOM and why it improves performance.",
              "What's the difference between state and props?",
              "How do you manage side effects in a functional component?"],
    "Communication": ["Describe a time you had to deliver difficult feedback.",
                       "How do you handle disagreements with a hiring manager?",
                       "Walk me through how you'd explain a rejection to a candidate."],
}
BEHAVIORAL_QUESTIONS = [
    "Tell me about a time you had to learn a new skill quickly for a project.",
    "Describe a conflict with a teammate and how you resolved it.",
    "What's a mistake you made at work and what did you learn from it?",
    "How do you prioritize tasks when everything feels urgent?",
]

EMAIL_TEMPLATES = {
    "Interview Invite": (
        "Subject: Interview Invitation — {role} at Our Company\n\n"
        "Hi {name},\n\n"
        "Thank you for applying for the {role} position. We were impressed by your "
        "background in {skills} and would like to invite you for an interview.\n\n"
        "Could you share your availability for next week?\n\n"
        "Best regards,\nTalent Acquisition Team"
    ),
    "Offer Letter": (
        "Subject: Offer of Employment — {role}\n\n"
        "Dear {name},\n\n"
        "Congratulations! We are delighted to offer you the position of {role}. "
        "Your experience with {skills} stood out to our panel throughout the process.\n\n"
        "We'll send the formal offer documents shortly. Welcome aboard!\n\n"
        "Best regards,\nTalent Acquisition Team"
    ),
    "Rejection": (
        "Subject: Update on Your Application — {role}\n\n"
        "Hi {name},\n\n"
        "Thank you for taking the time to interview for the {role} role. After careful "
        "consideration, we've decided to move forward with another candidate at this time.\n\n"
        "We were genuinely impressed by your {skills} background and encourage you to "
        "apply for future openings.\n\n"
        "Best regards,\nTalent Acquisition Team"
    ),
    "Follow-up": (
        "Subject: Following Up — {role} Application\n\n"
        "Hi {name},\n\n"
        "Just checking in regarding your application for the {role} position. We'd love "
        "to hear more about your experience with {skills} — let us know a good time to connect.\n\n"
        "Best regards,\nTalent Acquisition Team"
    ),
}

DEPARTMENT_COUNTS = {"Engineering": 3, "AI & Analytics": 4, "Human Resources": 1, "Sales": 2}

MONTHLY_HIRES = {"Feb": 3, "Mar": 5, "Apr": 4, "May": 6, "Jun": 7, "Jul": 5}
TIME_TO_HIRE = {"Feb": 24, "Mar": 22, "Apr": 20, "May": 19, "Jun": 18, "Jul": 17}
SOURCE_COUNTS = {"LinkedIn": 3, "Referral": 2, "Naukri": 2, "Campus Drive": 3}
FUNNEL = {"Applied": 42, "Screened": 28, "Interviewed": 15, "Offered": 6, "Hired": 4}

# ==================================================================
# Session State
# ==================================================================
defaults = {
    "chat_history": [], "screening_results": None, "parsed_resumes": [],
    "decision_log": [], "resume_chat_history": {},
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def skill_match(candidate_skills, required_skills):
    """Deterministic overlap-based match score (simulated 'AI' matching)."""
    if not required_skills:
        return 0
    overlap = len(set(candidate_skills) & set(required_skills))
    return round(overlap / len(required_skills) * 100)


# ==================================================================
# Sidebar Navigation
# ==================================================================
st.sidebar.markdown("## ✨ Recruitment Copilot")
NAV_ITEMS = [
    "🏠  HR Dashboard",
    "📝  Job Description & Bias Audit",
    "📤  Upload & Parse Resumes (AI)",
    "🎯  Resume Matching (AI)",
    "📊  Skill Gap Analyzer",
    "🏆  Candidate Ranking (AI)",
    "❓  Interview Questions (AI)",
    "💬  Resume Chat (AI)",
    "✉️  Email Generator (AI)",
    "📈  Analytics Dashboard",
    "✅  Final Decision",
    "🌱  Talent Management",
]
page_raw = st.sidebar.radio("Navigate", NAV_ITEMS, label_visibility="collapsed")
page = page_raw.split("  ", 1)[1]
st.sidebar.markdown("---")
st.sidebar.caption("Frontend Prototype · Streamlit · Mock Data · No Backend")

def hero(icon, title, subtitle_plain, subtitle_accent=""):
    st.markdown(f"""
    <div class="hero">
        <h1>{icon} {title}</h1>
        <p>{subtitle_plain} <span class="accent">{subtitle_accent}</span></p>
    </div>
    """, unsafe_allow_html=True)

# ==================================================================
# 1. HR DASHBOARD
# ==================================================================
if page == "HR Dashboard":
    hero("🏠", "HR Dashboard", "A quick pulse on hiring activity —", "across every department, in one view.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Candidates", len(CANDIDATES))
    col2.metric("Open Positions", 5)
    col3.metric("Shortlisted", 4, "+2")
    col4.metric("Avg. Time to Hire", "18 days", "-3 days")

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Candidates by Department")
    dept_df = pd.DataFrame({"Candidates": list(DEPARTMENT_COUNTS.values())}, index=list(DEPARTMENT_COUNTS.keys()))
    st.bar_chart(dept_df, color="#E8A33D")

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Candidate Overview")
    df = pd.DataFrame(CANDIDATES)[["Name", "Role", "Department", "Experience", "Status", "Source", "Applied"]]
    st.dataframe(df, use_container_width=True)

# ==================================================================
# 2. JOB DESCRIPTION & BIAS AUDIT
# ==================================================================
elif page == "Job Description & Bias Audit":
    hero("📝", "Job Description & Bias Audit", "Paste a JD and", "flag exclusionary language before you post it.")
    st.markdown('<div class="note-box">Bias check runs against a fixed keyword/phrase list — a simulated audit for this frontend prototype, not a live NLP model.</div>', unsafe_allow_html=True)

    role_pick = st.selectbox("Load a sample JD (optional)", ["— Blank —"] + list(JOB_DESCRIPTIONS.keys()))
    default_text = JOB_DESCRIPTIONS[role_pick]["sample_text"] if role_pick != "— Blank —" else ""
    jd_text = st.text_area("Job Description", value=default_text, height=180)

    if st.button("Run Bias Audit"):
        text_lower = jd_text.lower()
        flags = [(term, reason) for term, reason in BIAS_TERMS.items() if term in text_lower]
        word_count = max(len(jd_text.split()), 1)
        inclusivity_score = max(0, 100 - len(flags) * 12)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 2])
        with c1:
            st.metric("Inclusivity Score", f"{inclusivity_score}/100")
            st.metric("Flagged Phrases", len(flags))
        with c2:
            st.progress(inclusivity_score / 100)
            if inclusivity_score >= 80:
                st.markdown('<span class="badge badge-ok">✅ Looks inclusive</span>', unsafe_allow_html=True)
            elif inclusivity_score >= 50:
                st.markdown('<span class="badge badge-flag">⚠️ Needs revision</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-flag">🚩 High bias risk</span>', unsafe_allow_html=True)

        st.subheader("Flagged Language")
        if flags:
            for term, reason in flags:
                st.markdown(f"""
                <div class="candidate-card">
                    <div class="candidate-name">"{term}"</div>
                    <div class="candidate-meta">{reason}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No flagged phrases found in this job description.")

# ==================================================================
# 3. UPLOAD & PARSE RESUMES (AI)
# ==================================================================
elif page == "Upload & Parse Resumes (AI)":
    hero("📤", "Upload & Parse Resumes (AI)", "Drop resumes in, and get", "structured candidate data out.")
    st.markdown('<div class="note-box">Parsing is simulated: each uploaded file is deterministically mapped to mock extracted fields (no real OCR/NLP runs in this prototype).</div>', unsafe_allow_html=True)

    uploaded_files = st.file_uploader("Upload Resumes (PDF/DOCX)", type=["pdf", "docx"], accept_multiple_files=True)

    if uploaded_files and st.button("Parse Resumes"):
        results = []
        for f in uploaded_files:
            seed = sum(ord(c) for c in f.name)
            rng = random.Random(seed)
            base = CANDIDATES[seed % len(CANDIDATES)]
            results.append({
                "File": f.name,
                "Extracted Name": base["Name"],
                "Extracted Role": base["Role"],
                "Skills Found": ", ".join(base["Skills"]),
                "Experience (yrs)": base["Experience"],
                "Parse Confidence": f"{rng.randint(85, 99)}%",
            })
        st.session_state.parsed_resumes = results

    if st.session_state.parsed_resumes:
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Parsed Results")
        st.dataframe(pd.DataFrame(st.session_state.parsed_resumes), use_container_width=True)
        st.success(f"{len(st.session_state.parsed_resumes)} resume(s) parsed and ready to add to the candidate pool.")

# ==================================================================
# 4. RESUME MATCHING (AI)
# ==================================================================
elif page == "Resume Matching (AI)":
    hero("🎯", "Resume Matching (AI)", "Score every candidate against a", "job description, instantly.")

    role = st.selectbox("Select Job Description", list(JOB_DESCRIPTIONS.keys()))
    required = JOB_DESCRIPTIONS[role]["required_skills"]
    st.caption("Required skills: " + ", ".join(required))

    matches = []
    for c in CANDIDATES:
        score = skill_match(c["Skills"], required)
        matches.append({**c, "Match %": score})
    matches.sort(key=lambda x: x["Match %"], reverse=True)

    st.markdown("<br>", unsafe_allow_html=True)
    for c in matches:
        shortlisted = c["Match %"] >= 60
        card_class = "candidate-card shortlisted" if shortlisted else "candidate-card"
        badge = '<span class="badge badge-yes">✅ Strong Match</span>' if shortlisted else '<span class="badge badge-no">Below Threshold</span>'
        st.markdown(f"""
        <div class="{card_class}">
            <div class="candidate-name">{c['Name']} — {c['Match %']}% match</div>
            <div class="candidate-meta">{', '.join(c['Skills'])} · {c['Experience']} yrs exp · {c['Department']}</div>
        """, unsafe_allow_html=True)
        st.progress(c["Match %"] / 100)
        st.markdown(f"{badge}</div>", unsafe_allow_html=True)

# ==================================================================
# 5. SKILL GAP ANALYZER
# ==================================================================
elif page == "Skill Gap Analyzer":
    hero("📊", "Skill Gap Analyzer", "See exactly what's missing", "between a candidate and the role.")

    col1, col2 = st.columns(2)
    with col1:
        candidate_name = st.selectbox("Select Candidate", [c["Name"] for c in CANDIDATES])
    with col2:
        role = st.selectbox("Compare Against Role", list(JOB_DESCRIPTIONS.keys()))

    candidate = next(c for c in CANDIDATES if c["Name"] == candidate_name)
    required = set(JOB_DESCRIPTIONS[role]["required_skills"])
    have = set(candidate["Skills"])
    matched = have & required
    missing = required - have

    coverage = round(len(matched) / len(required) * 100) if required else 0
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader(f"{candidate_name} vs. {role}")
    st.progress(coverage / 100)
    st.caption(f"Skill coverage: {coverage}%")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**✅ Matched Skills**")
        if matched:
            for s in sorted(matched):
                st.markdown(f'<span class="badge badge-yes">{s}</span>', unsafe_allow_html=True)
        else:
            st.caption("None")
    with c2:
        st.markdown("**🚩 Missing Skills**")
        if missing:
            for s in sorted(missing):
                st.markdown(f'<span class="badge badge-flag">{s}</span>', unsafe_allow_html=True)
        else:
            st.caption("No gaps — full coverage!")

# ==================================================================
# 6. CANDIDATE RANKING (AI)
# ==================================================================
elif page == "Candidate Ranking (AI)":
    hero("🏆", "Candidate Ranking (AI)", "A blended leaderboard —", "match score + experience.")

    role = st.selectbox("Rank Candidates For Role", list(JOB_DESCRIPTIONS.keys()))
    required = JOB_DESCRIPTIONS[role]["required_skills"]
    pool = [c for c in CANDIDATES if c["Role"] == role] or CANDIDATES

    ranked = []
    for c in pool:
        match = skill_match(c["Skills"], required)
        composite = round(match * 0.7 + min(c["Experience"], 5) / 5 * 100 * 0.3)
        ranked.append({**c, "Match %": match, "Composite Score": composite})
    ranked.sort(key=lambda x: x["Composite Score"], reverse=True)

    medals = ["🥇", "🥈", "🥉"]
    st.markdown("<br>", unsafe_allow_html=True)
    for i, c in enumerate(ranked):
        medal = medals[i] if i < 3 else f"#{i+1}"
        st.markdown(f"""
        <div class="candidate-card{' shortlisted' if i < 3 else ''}">
            <div class="candidate-name">{medal}  {c['Name']} — Score {c['Composite Score']}</div>
            <div class="candidate-meta">Match {c['Match %']}% · {c['Experience']} yrs exp · {', '.join(c['Skills'])}</div>
        </div>
        """, unsafe_allow_html=True)

# ==================================================================
# 7. INTERVIEW QUESTIONS (AI)
# ==================================================================
elif page == "Interview Questions (AI)":
    hero("❓", "Interview Questions (AI)", "Pull a tailored question set", "from skill + behavioral banks.")

    candidate_name = st.selectbox("Select Candidate", [c["Name"] for c in CANDIDATES])
    candidate = next(c for c in CANDIDATES if c["Name"] == candidate_name)
    include_behavioral = st.checkbox("Include behavioral questions", value=True)

    if st.button("Generate Questions"):
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader(f"Interview Questions — {candidate_name}")
        for skill in candidate["Skills"]:
            if skill in INTERVIEW_QUESTION_BANK:
                st.markdown(f"**{skill}**")
                for q in INTERVIEW_QUESTION_BANK[skill]:
                    st.markdown(f"- {q}")
        if include_behavioral:
            st.markdown("**Behavioral**")
            seed = sum(ord(c) for c in candidate_name)
            rng = random.Random(seed)
            for q in rng.sample(BEHAVIORAL_QUESTIONS, k=min(3, len(BEHAVIORAL_QUESTIONS))):
                st.markdown(f"- {q}")

# ==================================================================
# 8. RESUME CHAT (AI)
# ==================================================================
elif page == "Resume Chat (AI)":
    candidate_name = st.selectbox("Chatting about", [c["Name"] for c in CANDIDATES], key="resume_chat_select")
    candidate = next(c for c in CANDIDATES if c["Name"] == candidate_name)
    hero("💬", f"Chatting about: {candidate_name} Resume", "Ask things like", '"what skills does this resume have?"')

    if candidate_name not in st.session_state.resume_chat_history:
        st.session_state.resume_chat_history[candidate_name] = []
    history = st.session_state.resume_chat_history[candidate_name]

    for msg in history:
        avatar = "🧑‍💼" if msg["role"] == "user" else "✨"
        with st.chat_message(msg["role"], avatar=avatar):
            st.write(msg["content"])

    def generate_resume_reply(query, candidate):
        q = query.lower()
        if "skill" in q:
            return "This resume lists the following skills: " + ", ".join(candidate["Skills"]) + "."
        if "experience" in q or "year" in q:
            return f"{candidate['Name']} has {candidate['Experience']} year(s) of experience as a {candidate['Role']}."
        if "role" in q or "position" in q:
            return f"{candidate['Name']} applied for the {candidate['Role']} role in {candidate['Department']}."
        if "status" in q or "stage" in q:
            return f"Current pipeline status: {candidate['Status']} (source: {candidate['Source']})."
        if "contact" in q or "email" in q:
            return f"You can reach {candidate['Name']} at {candidate['Email']}."
        return ("I can answer questions like 'what skills does this resume have', "
                "'how much experience do they have', or 'what's their status'.")

    user_input = st.chat_input("Ask about this resume...")
    if user_input:
        history.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.write(user_input)
        reply = generate_resume_reply(user_input, candidate)
        history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant", avatar="✨"):
            st.write(reply)

# ==================================================================
# 9. EMAIL GENERATOR (AI)
# ==================================================================
elif page == "Email Generator (AI)":
    hero("✉️", "Email Generator (AI)", "Draft candidate emails from", "a template in one click.")

    col1, col2 = st.columns(2)
    with col1:
        candidate_name = st.selectbox("Select Candidate", [c["Name"] for c in CANDIDATES])
    with col2:
        email_type = st.selectbox("Email Type", list(EMAIL_TEMPLATES.keys()))

    candidate = next(c for c in CANDIDATES if c["Name"] == candidate_name)

    if st.button("Generate Email"):
        draft = EMAIL_TEMPLATES[email_type].format(
            name=candidate["Name"], role=candidate["Role"], skills=", ".join(candidate["Skills"][:2])
        )
        st.markdown("<br>", unsafe_allow_html=True)
        st.text_area("Draft Email", value=draft, height=260)
        st.download_button("Download as .txt", draft, file_name=f"{candidate_name.replace(' ', '_')}_{email_type.replace(' ', '_')}.txt")

# ==================================================================
# 10. ANALYTICS DASHBOARD
# ==================================================================
elif page == "Analytics Dashboard":
    hero("📈", "Analytics Dashboard", "Hiring funnel, trends, and", "sourcing performance at a glance.")

    st.subheader("Hiring Funnel")
    funnel_df = pd.DataFrame({"Candidates": list(FUNNEL.values())}, index=list(FUNNEL.keys()))
    st.bar_chart(funnel_df, color="#1F1B3A")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Time to Hire (days)")
        st.line_chart(pd.DataFrame({"Days": list(TIME_TO_HIRE.values())}, index=list(TIME_TO_HIRE.keys())), color="#E8604C")
    with c2:
        st.subheader("Hires per Month")
        st.bar_chart(pd.DataFrame({"Hires": list(MONTHLY_HIRES.values())}, index=list(MONTHLY_HIRES.keys())), color="#E8A33D")

    st.subheader("Candidates by Source")
    st.bar_chart(pd.DataFrame({"Candidates": list(SOURCE_COUNTS.values())}, index=list(SOURCE_COUNTS.keys())), color="#3C9A5F")

# ==================================================================
# 11. FINAL DECISION
# ==================================================================
elif page == "Final Decision":
    hero("✅", "Final Decision", "Record the hiring call and", "keep an audit trail.")

    candidate_name = st.selectbox("Select Candidate", [c["Name"] for c in CANDIDATES])
    candidate = next(c for c in CANDIDATES if c["Name"] == candidate_name)

    st.markdown(f"""
    <div class="candidate-card">
        <div class="candidate-name">{candidate['Name']}</div>
        <div class="candidate-meta">{candidate['Role']} · {candidate['Department']} · {candidate['Experience']} yrs exp</div>
        <div class="candidate-meta">Skills: {', '.join(candidate['Skills'])}</div>
        <div class="candidate-meta">Current status: {candidate['Status']}</div>
    </div>
    """, unsafe_allow_html=True)

    decision = st.radio("Decision", ["Hire", "Hold", "Reject"], horizontal=True)
    comments = st.text_area("Panel Comments", placeholder="Notes for the record...")

    if st.button("Submit Decision"):
        st.session_state.decision_log.append({
            "Candidate": candidate_name, "Decision": decision, "Comments": comments,
            "Date": dt.date.today().isoformat(),
        })
        st.success(f"Decision recorded: {decision} — {candidate_name}")

    if st.session_state.decision_log:
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Decision Log")
        st.dataframe(pd.DataFrame(st.session_state.decision_log), use_container_width=True)

# ==================================================================
# 12. TALENT MANAGEMENT
# ==================================================================
elif page == "Talent Management":
    hero("🌱", "Talent Management", "Track hired talent from", "onboarding to growth planning.")

    hired = [c for c in CANDIDATES if c["Status"] == "Hired"]
    if not hired:
        st.info("No hired candidates yet — decisions made in Final Decision will appear here.")
    for c in hired:
        seed = sum(ord(ch) for ch in c["Name"])
        rng = random.Random(seed)
        onboarding_pct = rng.choice([40, 60, 80, 100])
        st.markdown(f"""
        <div class="candidate-card shortlisted">
            <div class="candidate-name">{c['Name']} — {c['Role']}</div>
            <div class="candidate-meta">{c['Department']} · Onboarding {onboarding_pct}% complete</div>
        """, unsafe_allow_html=True)
        st.progress(onboarding_pct / 100)
        st.markdown("<div class='candidate-meta'>Skill matrix: " + ", ".join(
            f"{s} ✅" for s in c["Skills"]) + "</div></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Team Skill Matrix")
    all_skills = sorted({s for c in CANDIDATES for s in c["Skills"]})
    matrix = pd.DataFrame(
        [[("✅" if s in c["Skills"] else "") for s in all_skills] for c in CANDIDATES],
        columns=all_skills, index=[c["Name"] for c in CANDIDATES],
    )
    st.dataframe(matrix, use_container_width=True)
