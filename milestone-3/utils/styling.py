"""
utils/styling.py
------------------------------------------------------------------
Light, enterprise-grade theme: warm ivory background, deep indigo
primary accent, amber secondary accent. Distinct from generic
Bootstrap-blue dashboards while staying professional (Workday /
Copilot inspired, but a warmer, more distinctive palette).
------------------------------------------------------------------
"""

import streamlit as st

PRIMARY = "#3B2F63"      # deep indigo — headers, buttons, primary accent
PRIMARY_LIGHT = "#5B4B8A"
ACCENT = "#C77D2B"       # warm amber — secondary accent, highlights
BG = "#FAF7F2"           # warm ivory background
CARD_BG = "#FFFFFF"
BORDER = "#E4DDD0"
TEXT_MAIN = "#211B2E"    # near-black with a violet tint, high contrast
TEXT_MUTED = "#6B6478"


def inject_global_css():
    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {BG};
            color: {TEXT_MAIN};
        }}

        /* Make ALL default text dark and readable */
        p, span, label, li, div, .stMarkdown, .stText {{
            color: {TEXT_MAIN};
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: {PRIMARY} !important;
        }}

        section[data-testid="stSidebar"] {{
            background: #F1EAE0;
            border-right: 1px solid {BORDER};
        }}
        section[data-testid="stSidebar"] * {{
            color: {TEXT_MAIN} !important;
        }}

        .copilot-header {{
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 18px 24px;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(59,47,99,0.10), rgba(199,125,43,0.08));
            border: 1px solid {BORDER};
            margin-bottom: 22px;
        }}
        .copilot-header h1 {{
            font-size: 1.5rem;
            margin: 0;
            color: {PRIMARY} !important;
        }}
        .copilot-header p {{
            margin: 0;
            color: {TEXT_MUTED};
            font-size: 0.9rem;
        }}

        .metric-card, .glass-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 2px 10px rgba(59,47,99,0.06);
        }}
        .metric-card div, .glass-card div {{ color: {TEXT_MAIN}; }}

        .badge {{
            display: inline-block;
            padding: 3px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }}
        .badge-green {{ background: #E4F3EA; color: #1C7C4D; border: 1px solid #1C7C4D; }}
        .badge-amber {{ background: #FBEBD8; color: #A85D00; border: 1px solid #A85D00; }}
        .badge-red   {{ background: #FBE6E4; color: #B33A2E; border: 1px solid #B33A2E; }}
        .badge-violet{{ background: #EDE8F5; color: {PRIMARY}; border: 1px solid {PRIMARY}; }}

        .ai-box {{
            background: #F5F1FA;
            border-left: 4px solid {PRIMARY};
            border-radius: 10px;
            padding: 14px 18px;
            margin-top: 10px;
            font-size: 0.95rem;
            line-height: 1.6;
            color: {TEXT_MAIN};
        }}

        /* Text inputs / text areas — clear borders, dark readable text */
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
            background: #FFFFFF !important;
            color: {TEXT_MAIN} !important;
            border: 1.5px solid {BORDER} !important;
            border-radius: 8px !important;
        }}
        .stTextInput input:focus, .stTextArea textarea:focus {{
            border-color: {PRIMARY} !important;
            box-shadow: 0 0 0 2px rgba(59,47,99,0.15) !important;
        }}

        div.stButton > button {{
            background: {PRIMARY};
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            padding: 0.5rem 1.2rem;
            font-weight: 600;
        }}
        div.stButton > button:hover {{
            background: {PRIMARY_LIGHT};
        }}
        div.stDownloadButton > button {{
            background: {ACCENT};
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            font-weight: 600;
        }}

        .stProgress > div > div > div > div {{
            background-image: linear-gradient(90deg, {PRIMARY}, {ACCENT});
        }}

        [data-testid="stChatMessage"] {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 12px;
        }}

        hr {{ border-color: {BORDER}; }}

        /* ---- Sidebar navigation as clean clickable boxes ---- */
        section[data-testid="stSidebar"] div[role="radiogroup"] {{
            gap: 6px;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
            display: flex;
            align-items: center;
            background: #FFFFFF;
            border: 1.5px solid {BORDER};
            border-radius: 10px;
            padding: 10px 14px;
            margin-bottom: 6px;
            cursor: pointer;
            transition: all 0.15s ease;
            box-shadow: 0 1px 3px rgba(59,47,99,0.05);
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
            border-color: {PRIMARY};
            background: #F5F1FA;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
            background: {PRIMARY};
            border-color: {PRIMARY};
            box-shadow: 0 2px 8px rgba(59,47,99,0.25);
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p,
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) div {{
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"] {{
            position: absolute;
            opacity: 0;
            width: 0;
            height: 0;
        }}

        /* ---- Extra polish: accent top-border on cards, nicer tabs/expanders ---- */
        .metric-card {{
            border-top: 3px solid {ACCENT};
        }}
        .glass-card {{
            border-left: 3px solid {PRIMARY};
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 4px;
            border-bottom: 1.5px solid {BORDER};
        }}
        .stTabs [data-baseweb="tab"] {{
            background: #F1EAE0;
            border-radius: 8px 8px 0 0;
            padding: 8px 18px;
            color: {TEXT_MUTED};
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background: {PRIMARY} !important;
            color: #FFFFFF !important;
        }}
        details[data-testid="stExpander"] {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            box-shadow: 0 1px 4px rgba(59,47,99,0.05);
        }}
        summary {{
            font-weight: 600;
            color: {PRIMARY} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(icon: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="copilot-header">
            <div style="font-size:2rem;">{icon}</div>
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    mapping = {
        "Shortlisted": "badge-green",
        "Hold": "badge-amber",
        "Rejected": "badge-red",
        "Not Reviewed": "badge-violet",
        "Employee": "badge-green",
    }
    cls = mapping.get(status, "badge-violet")
    return f'<span class="badge {cls}">{status}</span>'
