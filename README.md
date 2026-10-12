# AI Recruitment & Talent Management Copilot

An AI-powered recruitment and talent management platform built as part of the Infosys Virtual Internship, developed across structured milestones. Each milestone lives in its own folder and represents a complete, runnable snapshot of the project at that stage.

---

## 👥 Project Scope & Team Collaboration

This project was developed during the **Infosys Springboard Virtual Internship 7.0**:
- **Milestones 1–3 (Individual Core Modules):** Built independently to establish the core Streamlit interface, local LLM integrations (Ollama / Llama 3.2), and database persistence (SQLite).
- **Milestone 4 / Integrated Platform (Team Collaboration):** Final system integration, end-to-end testing, and cross-module refinements were completed collaboratively as part of a team effort.

---

## 📌 Milestones

| Folder | Description |
|---|---|
| [`milestone-1/`](./milestone-1) | Frontend-only Streamlit prototype. Single-file app, all data mocked, no backend. Establishes the UI/UX for the full 12-module workflow. |
| [`milestone-2/`](./milestone-2) | Modular rebuild with real local AI. Integrates Ollama (Llama 3.2) for resume parsing, matching, ranking, question generation, and chat. Adds a Bias & DEI Blind Spot Scanner and shared session state across modules. |
| [`milestone-3/`](./milestone-3) | Production-shaped version. Adds HR login/authentication, SQLite persistence, multi-round interview scheduling (HR / Technical / Managerial), and Onboarding & Employee Conversion — completing the full hire-to-employee lifecycle. |

---

## 🔄 Overall Workflow (Milestone 3)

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

## 🚀 Running a milestone

Each milestone folder is self-contained. From inside the folder:

```bash
pip install -r requirements.txt
streamlit run app.py
Milestones 2 and 3 additionally require Ollama running
locally with the llama3.2 model pulled:

Bash
ollama pull llama3.2
ollama serve
👤 Author & Acknowledgments
Author: Sujitha A H

Program: Infosys Springboard Virtual Internship 7.0


<Elicitations message="What would you like to do next?">
  <Elicitation label="I updated my README!" query="I updated my README with the transparent team collaboration note! What should we do next?"/>
  <Elicitation label="Review presentation goals" query="Let's pivot back to preparing for my Oct 15 presentation."/>
</Elicitations>
