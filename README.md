# AI Recruitment & Talent Management Copilot

An AI-powered recruitment and talent management platform built as part of the Infosys Virtual Internship, developed across structured milestones. Each milestone lives in its own folder and represents a complete, runnable snapshot of the project at that stage.

---

## 👥 Team Collaboration & Credits

This project was built during the **Infosys Springboard Virtual Internship 7.0** as part of a 4-member team.

- **Milestones 1–3 (Individual Core Modules):** Built independently by **Sujitha A H** (UI/UX layout, local Ollama/Llama 3.2 AI integration, and SQLite database setup).
- **Milestone 4 (Full System Integration):** 
  - **Full Implementation Lead:** **[Aegula Sandeep](https://github.com/Sandeep-aegula/AI-Driven-Smart-Hiring-Platform-with-Candidate-Matching-Copilot)** (developed and integrated the complete final pipeline)
  - **Team Contributors:** Sujitha A H, Janavi, and Lalitha Swaroop Jagu

---

## 📌 Milestones Overview

| Folder / Repository | Description |
|---|---|
| [`milestone-1/`](./milestone-1) | Frontend-only Streamlit prototype. Single-file app, all data mocked, no backend. Establishes the UI/UX for the full 12-module workflow. |
| [`milestone-2/`](./milestone-2) | Modular rebuild with real local AI. Integrates Ollama (Llama 3.2) for resume parsing, matching, ranking, question generation, and chat. Adds a Bias & DEI Blind Spot Scanner and shared session state across modules. |
| [`milestone-3/`](./milestone-3) | Production-shaped version. Adds HR login/authentication, SQLite persistence, multi-round interview scheduling (HR / Technical / Managerial), and Onboarding & Employee Conversion — completing the full hire-to-employee lifecycle. |
| [**Milestone 4 (Full Repo)**](https://github.com/Sandeep-aegula/AI-Driven-Smart-Hiring-Platform-with-Candidate-Matching-Copilot) | Full integrated platform combining all modules into an end-to-end system (developed & maintained by Aegula Sandeep). |

---

## 🔄 Overall Workflow

HR Login → Job Posting → Candidate Applications → AI Resume Parsing & Matching
→ Skill Gap Analysis → AI Candidate Ranking → Multi-Round Interviews (HR,
Technical, Managerial) → Final Decision → Onboarding & Employee Conversion →
Talent Management (skill development, career growth, retention analytics)

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **AI:** Ollama running Llama 3.2 (local, private inference)
- **Data:** SQLite (milestone 3), pdfplumber for resume parsing
- **Visualization:** Plotly

---

## 🚀 Running a Milestone

Each milestone folder is self-contained. From inside the folder:

```bash
pip install -r requirements.txt
streamlit run app.py
Milestones 2 and 3 additionally require Ollama running locally with the llama3.2 model pulled:

Bash
ollama pull llama3.2
ollama serve
👤 Team & Acknowledgments
Primary Author & Repository Maintainer: Sujitha A H

Full Integration Lead (Milestone 4): Aegula Sandeep

Team Members: Janavi, Lalitha Swaroop Jagu

Program: Infosys Springboard Virtual Internship 7.0
