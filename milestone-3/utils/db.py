"""
utils/db.py — SQLite persistence layer
------------------------------------------------------------------
Everything the app needs to survive a restart lives here: HR login
accounts, the active job posting, candidates, per-round interview
tracking, onboarding records, and converted employees.

st.session_state stays the live, in-memory copy each module reads
and writes during a session (as before) — this module is the
read-at-startup / write-on-change persistence behind it, so nothing
above modules/ needs to change how it talks to session_state.
------------------------------------------------------------------
"""

import os
import json
import sqlite3
import hashlib
import secrets
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recruitment_copilot.db")

INTERVIEW_ROUND_NAMES = ["HR Round", "Technical Round", "Managerial Round"]


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS hr_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            title TEXT, department TEXT, location TEXT,
            experience_required TEXT, description TEXT,
            required_skills TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id TEXT PRIMARY KEY,
            name TEXT, email TEXT,
            experience_years INTEGER,
            education TEXT,
            skills TEXT,
            certifications TEXT,
            projects TEXT,
            resume_text TEXT,
            status TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS interview_rounds (
            candidate_id TEXT,
            round_name TEXT,
            date TEXT, time TEXT, interviewer TEXT, mode TEXT,
            status TEXT DEFAULT 'Not Scheduled',
            feedback TEXT,
            PRIMARY KEY (candidate_id, round_name)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS onboarding (
            candidate_id TEXT PRIMARY KEY,
            joining_date TEXT, manager TEXT, designation TEXT, department TEXT,
            docs_verified INTEGER DEFAULT 0,
            offer_finalized INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            candidate_id TEXT PRIMARY KEY,
            name TEXT, email TEXT, department TEXT, designation TEXT,
            joining_date TEXT, manager TEXT, skills TEXT,
            converted_at TEXT
        )
    """)

    conn.commit()

    # Seed one default HR account if none exist yet
    cur.execute("SELECT COUNT(*) as n FROM hr_users")
    if cur.fetchone()["n"] == 0:
        create_hr_user("admin", "admin123", "Default HR Admin")

    conn.close()


# ------------------------- Auth -------------------------

def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def create_hr_user(username: str, password: str, full_name: str = "") -> bool:
    conn = get_connection()
    try:
        salt = secrets.token_hex(16)
        pw_hash = _hash_password(password, salt)
        conn.execute(
            "INSERT INTO hr_users (username, salt, password_hash, full_name, created_at) VALUES (?, ?, ?, ?, ?)",
            (username, salt, pw_hash, full_name, datetime.now().isoformat()),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def verify_hr_login(username: str, password: str):
    conn = get_connection()
    row = conn.execute("SELECT * FROM hr_users WHERE username = ?", (username,)).fetchone()
    conn.close()
    if not row:
        return None
    if _hash_password(password, row["salt"]) == row["password_hash"]:
        return {"username": row["username"], "full_name": row["full_name"]}
    return None


# ------------------------- Jobs -------------------------

def save_job(job: dict, job_id: str = "JOB-001"):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO jobs (id, title, department, location, experience_required, description, required_skills)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title, department=excluded.department, location=excluded.location,
            experience_required=excluded.experience_required, description=excluded.description,
            required_skills=excluded.required_skills
        """,
        (job_id, job["title"], job["department"], job["location"], job["experience_required"],
         job["description"], json.dumps(job["required_skills"])),
    )
    conn.commit()
    conn.close()


def load_job(job_id: str = "JOB-001"):
    conn = get_connection()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "title": row["title"], "department": row["department"], "location": row["location"],
        "experience_required": row["experience_required"], "description": row["description"],
        "required_skills": json.loads(row["required_skills"]),
    }


# ------------------------- Candidates -------------------------

def save_candidate(c: dict):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO candidates (id, name, email, experience_years, education, skills, certifications, projects, resume_text, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name, email=excluded.email, experience_years=excluded.experience_years,
            education=excluded.education, skills=excluded.skills, certifications=excluded.certifications,
            projects=excluded.projects, resume_text=excluded.resume_text, status=excluded.status
        """,
        (c["id"], c["name"], c["email"], c.get("experience_years"), c.get("education"),
         json.dumps(c.get("skills", [])), json.dumps(c.get("certifications", [])),
         json.dumps(c.get("projects", [])), c.get("resume_text", ""), c.get("status", "Not Reviewed")),
    )
    conn.commit()
    conn.close()


def load_candidates():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM candidates").fetchall()
    conn.close()
    result = []
    for row in rows:
        result.append({
            "id": row["id"], "name": row["name"], "email": row["email"],
            "experience_years": row["experience_years"], "education": row["education"],
            "skills": json.loads(row["skills"] or "[]"),
            "certifications": json.loads(row["certifications"] or "[]"),
            "projects": json.loads(row["projects"] or "[]"),
            "resume_text": row["resume_text"], "status": row["status"],
        })
    return result


# ------------------------- Interview Rounds -------------------------

def save_interview_round(candidate_id: str, round_name: str, data: dict):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO interview_rounds (candidate_id, round_name, date, time, interviewer, mode, status, feedback)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(candidate_id, round_name) DO UPDATE SET
            date=excluded.date, time=excluded.time, interviewer=excluded.interviewer,
            mode=excluded.mode, status=excluded.status, feedback=excluded.feedback
        """,
        (candidate_id, round_name, data.get("date", ""), data.get("time", ""),
         data.get("interviewer", ""), data.get("mode", "Online"),
         data.get("status", "Not Scheduled"), data.get("feedback", "")),
    )
    conn.commit()
    conn.close()


def load_all_interview_rounds():
    """Returns {candidate_id: {round_name: {date, time, interviewer, mode, status, feedback}}}"""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM interview_rounds").fetchall()
    conn.close()
    result = {}
    for row in rows:
        result.setdefault(row["candidate_id"], {})[row["round_name"]] = {
            "date": row["date"], "time": row["time"], "interviewer": row["interviewer"],
            "mode": row["mode"], "status": row["status"], "feedback": row["feedback"],
        }
    return result


# ------------------------- Onboarding -------------------------

def save_onboarding(candidate_id: str, data: dict):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO onboarding (candidate_id, joining_date, manager, designation, department, docs_verified, offer_finalized)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(candidate_id) DO UPDATE SET
            joining_date=excluded.joining_date, manager=excluded.manager, designation=excluded.designation,
            department=excluded.department, docs_verified=excluded.docs_verified, offer_finalized=excluded.offer_finalized
        """,
        (candidate_id, data.get("joining_date", ""), data.get("manager", ""),
         data.get("designation", ""), data.get("department", ""),
         int(data.get("docs_verified", False)), int(data.get("offer_finalized", False))),
    )
    conn.commit()
    conn.close()


def load_all_onboarding():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM onboarding").fetchall()
    conn.close()
    result = {}
    for row in rows:
        result[row["candidate_id"]] = {
            "joining_date": row["joining_date"], "manager": row["manager"],
            "designation": row["designation"], "department": row["department"],
            "docs_verified": bool(row["docs_verified"]), "offer_finalized": bool(row["offer_finalized"]),
        }
    return result


# ------------------------- Employees -------------------------

def convert_to_employee(candidate: dict, onboarding: dict):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO employees (candidate_id, name, email, department, designation, joining_date, manager, skills, converted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(candidate_id) DO UPDATE SET
            name=excluded.name, email=excluded.email, department=excluded.department,
            designation=excluded.designation, joining_date=excluded.joining_date,
            manager=excluded.manager, skills=excluded.skills
        """,
        (candidate["id"], candidate["name"], candidate["email"], onboarding.get("department", ""),
         onboarding.get("designation", ""), onboarding.get("joining_date", ""),
         onboarding.get("manager", ""), json.dumps(candidate.get("skills", [])),
         datetime.now().isoformat()),
    )
    conn.execute("UPDATE candidates SET status = 'Employee' WHERE id = ?", (candidate["id"],))
    conn.commit()
    conn.close()


def load_employees():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM employees").fetchall()
    conn.close()
    result = []
    for row in rows:
        result.append({
            "candidate_id": row["candidate_id"], "name": row["name"], "email": row["email"],
            "department": row["department"], "designation": row["designation"],
            "joining_date": row["joining_date"], "manager": row["manager"],
            "skills": json.loads(row["skills"] or "[]"),
        })
    return result
