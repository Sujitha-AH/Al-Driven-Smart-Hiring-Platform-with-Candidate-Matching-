"""
utils/dummy_data.py
------------------------------------------------------------------
Seed data so every module has something to render on first load,
before the recruiter uploads a real JD or resumes. Also used as
fallback data for the analytics dashboard.
------------------------------------------------------------------
"""

SAMPLE_JOB_DESCRIPTION = {
    "title": "Data Scientist - Trainee",
    "department": "AI & Analytics",
    "location": "Chennai, India",
    "experience_required": "0-2 years",
    "description": (
        "We are looking for a Data Scientist Trainee to build predictive "
        "models, analyze large datasets, and communicate insights to "
        "stakeholders. The ideal candidate is comfortable with Python, "
        "SQL, statistics, and has exposure to machine learning frameworks."
    ),
    "required_skills": [
        "Python", "SQL", "Machine Learning", "Statistics",
        "Pandas", "scikit-learn", "Data Visualization", "Communication",
    ],
}

SAMPLE_CANDIDATES = [
    {
        "id": "CAND-001",
        "name": "Ananya Rao",
        "email": "ananya.rao@example.com",
        "experience_years": 1,
        "education": "B.E. Computer Science, Anna University",
        "skills": ["Python", "SQL", "Pandas", "scikit-learn", "Power BI"],
        "resume_text": (
            "Ananya Rao is a Computer Science graduate with 1 year of "
            "experience in data analytics. Proficient in Python, SQL, "
            "Pandas and Power BI. Built a churn prediction model using "
            "scikit-learn during her internship at a fintech startup."
        ),
        "certifications": [],
        "projects": [],
        "status": "Not Reviewed",
    },
    {
        "id": "CAND-002",
        "name": "Rahul Mehta",
        "email": "rahul.mehta@example.com",
        "experience_years": 2,
        "education": "M.Sc. Statistics, Delhi University",
        "skills": ["Python", "Statistics", "Machine Learning", "R", "SQL"],
        "resume_text": (
            "Rahul Mehta holds an M.Sc. in Statistics and has 2 years of "
            "experience as a data analyst. Strong background in "
            "statistical modeling, hypothesis testing, and machine "
            "learning using Python and R."
        ),
        "certifications": [],
        "projects": [],
        "status": "Not Reviewed",
    },
    {
        "id": "CAND-003",
        "name": "Sneha Iyer",
        "email": "sneha.iyer@example.com",
        "experience_years": 0,
        "education": "B.Tech IT, VIT Chennai",
        "skills": ["Python", "Java", "MySQL", "HTML/CSS"],
        "resume_text": (
            "Sneha Iyer is a fresh graduate in Information Technology "
            "with academic projects in web development and databases. "
            "Familiar with Python basics and MySQL, currently upskilling "
            "in machine learning."
        ),
        "certifications": [],
        "projects": [],
        "status": "Not Reviewed",
    },
    {
        "id": "CAND-004",
        "name": "Karthik Subramanian",
        "email": "karthik.s@example.com",
        "experience_years": 3,
        "education": "B.E. Computer Science, SJCE",
        "skills": [
            "Python", "SQL", "Machine Learning", "Deep Learning",
            "TensorFlow", "Data Visualization", "Statistics",
        ],
        "resume_text": (
            "Karthik Subramanian has 3 years of experience building ML "
            "pipelines and dashboards for a retail analytics firm. "
            "Skilled in TensorFlow, SQL, and statistical modeling, with "
            "a track record of deploying models into production."
        ),
        "certifications": [],
        "projects": [],
        "status": "Not Reviewed",
    },
]

# Dummy data for the Talent Management module's Retention Analytics tab
RETENTION_ANALYTICS = {
    "departments": ["Engineering", "AI & Analytics", "Sales", "Customer Success", "Design"],
    "retention_rate": [91, 88, 79, 84, 93],
    "avg_tenure_months": [28, 22, 15, 19, 31],
    "attrition_risk": {
        "Low Risk": 62,
        "Medium Risk": 27,
        "High Risk": 11,
    },
    "engagement_trend": {
        "quarters": ["Q3'25", "Q4'25", "Q1'26", "Q2'26"],
        "scores": [74, 76, 71, 79],
    },
}

# Dummy historical stats purely for the analytics dashboard
ANALYTICS_HISTORY = {
    "months": ["Feb", "Mar", "Apr", "May", "Jun", "Jul"],
    "applications": [42, 55, 61, 48, 70, 66],
    "shortlisted": [10, 14, 16, 11, 18, 17],
    "hired": [2, 3, 4, 2, 5, 4],
    "avg_time_to_hire_days": [21, 19, 23, 20, 18, 17],
    "source_breakdown": {
        "Campus Drive": 38,
        "Referral": 22,
        "Job Portal": 27,
        "LinkedIn": 13,
    },
}
