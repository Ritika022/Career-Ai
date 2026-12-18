
import streamlit as st
import database
import ai_engine
import html
import json
import pandas as pd

import pdf_generator
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareerAI | Career Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

database.create_database()

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "current_page": "Dashboard",
    "show_add": False,
    "editing_id": None,
    "delete_id": None,
    "selected_career": None,
    "interview_started": False,
    "interview_role": "Software Developer"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    st.session_state.current_page = page
    st.rerun()



# --------------------------------------------------
# LIQUID GLASS DESIGN SYSTEM
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&family=Space+Grotesk:wght@600;700;800&display=swap');

:root {
    --bg-main: #fdf7f8;
    --sidebar-bg: #f8eaea;
    --sidebar-pill: #fcf6f7;
    --sidebar-active: #f7dbe2;
    --card-bg: rgba(255, 250, 251, 0.88);
    --border-blush: #f1d9df;
    --border-subtle: #f4e1e6;
    --text-dark: #2d1f24;
    --text-muted: #7e666e;
    --rose-accent: #c96480;
    --peach-start: #ecc2b3;
    --pink-mid: #f2a7be;
    --magenta-end: #f4b6e3;
}

/* MAIN SOFT BLUSH CANVAS */

.stApp {
    background:
        radial-gradient(circle at 15% 18%, rgba(246, 212, 206, 0.55), transparent 42%),
        radial-gradient(circle at 88% 45%, rgba(245, 208, 232, 0.55), transparent 48%),
        radial-gradient(circle at 50% 90%, rgba(252, 232, 236, 0.6), transparent 50%),
        #fdf8f9;
    color: var(--text-dark);
    font-family: 'DM Sans', sans-serif;
}

.stApp:before,
.stApp:after {
    display: none;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

.main .block-container {
    max-width: 1440px;
    padding: 2rem 2.75rem 4rem;
}

/* TOP STREAMLIT HEADER BAR */

header[data-testid="stHeader"] {
    background: rgba(253, 247, 248, 0.85);
    backdrop-filter: blur(8px);
}

/* TYPOGRAPHY */

h1, h2, h3 {
    font-family: 'Plus Jakarta Sans', 'Space Grotesk', sans-serif;
    color: var(--text-dark);
    letter-spacing: -0.02em;
}

p, label {
    color: var(--text-dark);
}

/* PALE ROSE-BLUSH SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f8eaea 0%, #f6e4e7 100%);
    border-right: 1px solid #ecd5da;
}

[data-testid="stSidebar"] > div:first-child {
    background: transparent;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #7d636b;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(185, 132, 148, 0.22);
}

/* BRANDING */

.brand-box {
    text-align: center;
    padding: 14px 8px 24px;
}

.brand-symbol {
    width: 82px;
    height: 70px;
    margin: auto;
    display: block;
    object-fit: contain;
    filter: hue-rotate(305deg) saturate(0.85) brightness(1.02);
}

.brand-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 24px;
    font-weight: 800;
    color: #2d1f24;
    margin-top: 10px;
    letter-spacing: -0.02em;
}

.brand-caption {
    font-size: 9px;
    color: #8b7078;
    letter-spacing: 2.4px;
    font-weight: 700;
    margin-top: 3px;
}

/* SIDEBAR NAVIGATION BUTTONS */

[data-testid="stSidebar"] .stButton > button {
    background: #fcf6f7;
    border: 1px solid #edd9de;
    color: #4a353c;
    border-radius: 10px;
    text-align: center;
    justify-content: center;
    font-weight: 600;
    font-size: 13.5px;
    padding: 11px 14px;
    min-height: 44px;
    box-shadow: 0 1px 4px rgba(168, 108, 126, 0.05);
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #f9eaee;
    border-color: #e4bcc6;
    color: #2d1f24;
    transform: translateY(-1px);
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(180deg, #f9e1e7 0%, #f5d3dc 100%);
    color: #2d1f24;
    font-weight: 700;
    border: 1px solid #e3b2bf;
    box-shadow: 0 3px 10px rgba(212, 134, 156, 0.18);
}

[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: linear-gradient(180deg, #f6d8e0 0%, #f1c8d3 100%);
    color: #2d1f24;
}

/* PEACH-TO-PINK GRADIENT HERO BANNER */

.hero {
    position: relative;
    overflow: hidden;
    padding: 46px 48px;
    border-radius: 22px;
    background:
        radial-gradient(circle at 86% 45%, rgba(255, 255, 255, 0.28), transparent 52%),
        linear-gradient(112deg, #ecc3b4 0%, #f1a6bc 54%, #f4b7e3 100%);
    border: 1px solid rgba(235, 174, 192, 0.55);
    box-shadow: 0 12px 28px rgba(214, 145, 168, 0.16);
    animation: fadeUp 0.5s ease;
}

.hero:before {
    display: none;
}

/* Soft translucent 4-point star watermark on right */
.hero:after {
    content: "✦";
    position: absolute;
    right: 68px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 165px;
    line-height: 1;
    color: rgba(255, 255, 255, 0.28);
    pointer-events: none;
}

.hero-label {
    color: #4a2c35;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-bottom: 14px;
    position: relative;
    z-index: 1;
}

.hero h1 {
    font-size: clamp(32px, 3.6vw, 44px);
    font-weight: 800;
    line-height: 1.15;
    color: #ffffff;
    margin: 0 0 16px 0;
    text-shadow: 0 1px 12px rgba(175, 105, 126, 0.16);
    position: relative;
    z-index: 1;
}

.hero p {
    color: rgba(255, 255, 255, 0.94);
    font-size: 15px;
    max-width: 600px;
    line-height: 1.65;
    margin: 0;
    position: relative;
    z-index: 1;
}

.page-kicker {
    color: #c96480;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
}

/* SECTION HEADINGS */

.section-heading {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 20px;
    font-weight: 800;
    color: #2d1f24;
    margin: 30px 0 16px;
}

/* FROSTED BLUSH-WHITE STAT CARDS */

.stat-card {
    position: relative;
    overflow: hidden;
    min-height: 155px;
    padding: 24px 26px;
    border-radius: 18px;
    background: rgba(255, 251, 252, 0.85);
    backdrop-filter: blur(12px);
    border: 1px solid var(--border-subtle);
    box-shadow: 0 4px 18px rgba(185, 125, 145, 0.05);
    transition: all 0.25s ease;
    animation: fadeUp 0.45s ease;
}

.stat-card:hover {
    transform: translateY(-4px);
    border-color: #e6bfc9;
    box-shadow: 0 12px 26px rgba(196, 125, 148, 0.11);
}

.stat-icon {
    color: #b86b82;
    font-size: 18px;
    font-weight: 700;
}

.stat-label {
    color: #7e666e;
    font-size: 10.5px;
    letter-spacing: 1.2px;
    font-weight: 700;
    text-transform: uppercase;
    margin-top: 14px;
}

.stat-value {
    color: #2d1f24;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 32px;
    font-weight: 800;
    margin-top: 4px;
    line-height: 1.2;
}

.stat-note {
    color: #9e868e;
    font-size: 12px;
    margin-top: 6px;
}

/* FROSTED BLUSH-WHITE FEATURE CARDS */

.feature-card {
    position: relative;
    min-height: 180px;
    padding: 24px 26px;
    margin-bottom: 12px;
    border-radius: 18px;
    background: rgba(255, 251, 252, 0.85);
    backdrop-filter: blur(12px);
    border: 1px solid var(--border-subtle);
    box-shadow: 0 4px 18px rgba(185, 125, 145, 0.05);
    transition: all 0.25s ease;
    animation: fadeUp 0.45s ease;
}

.feature-card:hover {
    transform: translateY(-4px);
    border-color: #e6bfc9;
    box-shadow: 0 12px 28px rgba(196, 125, 148, 0.12);
}

.feature-icon {
    width: 46px;
    height: 46px;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 22px;
    border-radius: 13px;
    background: #fbecef;
    border: 1px solid #f2d5dd;
    margin-bottom: 14px;
}

.feature-card h3 {
    color: #2d1f24;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 6px;
}

.feature-card p {
    color: #7e666e;
    font-size: 13.5px;
    line-height: 1.6;
}

/* PROFILE CARDS */

.profile-card {
    padding: 26px;
    border-radius: 18px;
    background: rgba(255, 251, 252, 0.9);
    border: 1px solid var(--border-subtle);
    box-shadow: 0 4px 18px rgba(185, 125, 145, 0.05);
}

.avatar {
    width: 68px;
    height: 68px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 18px;
    color: #ffffff;
    font-size: 24px;
    font-weight: 800;
    background: linear-gradient(135deg, #e59eb2, #e99fd4);
    box-shadow: 0 6px 16px rgba(214, 134, 160, 0.28);
}

.profile-name {
    color: #2d1f24;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 22px;
    font-weight: 800;
}

.profile-muted {
    color: #7e666e;
    font-size: 13px;
}

.profile-label {
    color: #c96480;
    font-weight: 800;
    font-size: 10.5px;
    letter-spacing: 1.4px;
    margin-top: 18px;
}

.profile-value {
    color: #3d2c32;
    font-size: 14px;
    margin-top: 5px;
}

/* MAIN AREA BUTTONS */

/* MAIN AREA BUTTONS */

[data-testid="stMain"] .stButton > button,
[data-testid="stMain"] .stFormSubmitButton > button,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button {
    min-height: 42px;
    border-radius: 11px;
    color: #3d2c32 !important;
    font-weight: 600;
    font-size: 13.5px;
    background: #ffffff !important;
    border: 1px solid #edd9de !important;
    box-shadow: 0 2px 6px rgba(185, 125, 145, 0.06) !important;
    transition: all 0.2s ease;
}

[data-testid="stMain"] .stButton > button p,
[data-testid="stMain"] .stFormSubmitButton > button p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button p {
    color: #3d2c32 !important;
}

[data-testid="stMain"] .stButton > button:hover,
[data-testid="stMain"] .stFormSubmitButton > button:hover,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button:hover,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button:hover {
    background: #fbecef !important;
    color: #a84b66 !important;
    border-color: #e3b4c1 !important;
    transform: translateY(-2px);
}

[data-testid="stMain"] .stButton > button:hover p,
[data-testid="stMain"] .stFormSubmitButton > button:hover p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button:hover p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button:hover p {
    color: #a84b66 !important;
}

[data-testid="stMain"] .stButton > button[kind="primary"],
[data-testid="stMain"] .stFormSubmitButton > button[kind="primary"],
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button[kind="primary"],
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg, #e497ad, #e799cf) !important;
    color: #ffffff !important;
    border: 1px solid #d9829c !important;
    box-shadow: 0 4px 12px rgba(212, 130, 156, 0.28) !important;
}

[data-testid="stMain"] .stButton > button[kind="primary"] p,
[data-testid="stMain"] .stFormSubmitButton > button[kind="primary"] p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button[kind="primary"] p,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stFormSubmitButton > button[kind="primary"] p {
    color: #ffffff !important;
}

[data-testid="stMain"] .stButton > button[kind="primary"]:hover,
[data-testid="stAppViewContainer"] section:not([data-testid="stSidebar"]) .stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #da869e, #de87c3) !important;
    color: #ffffff !important;
}

/* INPUTS & SELECTS */

.stTextInput input,
.stTextArea textarea {
    color: #2d1f24 !important;
    background: #ffffff !important;
    border: 1px solid #e6cfd5 !important;
    border-radius: 11px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #d9829c !important;
    box-shadow: 0 0 0 3px rgba(217, 130, 156, 0.16) !important;
}

.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    color: #2d1f24 !important;
    background: #ffffff !important;
    border: 1px solid #e6cfd5 !important;
    border-radius: 11px !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #ffffff !important;
    border: 1px solid #f1d9df !important;
}

[data-baseweb="menu"] * {
    color: #2d1f24 !important;
}

/* CONTAINERS, FORMS & METRICS */

div[data-testid="stForm"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 251, 252, 0.88);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    box-shadow: 0 4px 18px rgba(185, 125, 145, 0.05);
    padding: 20px;
}

[data-testid="stMetric"] {
    background: rgba(255, 251, 252, 0.88);
    border: 1px solid var(--border-subtle);
    padding: 16px;
    border-radius: 15px;
    box-shadow: 0 4px 14px rgba(185, 125, 145, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #7e666e;
}

[data-testid="stMetricValue"] {
    color: #2d1f24;
}

/* PROGRESS BAR */

.stProgress > div {
    background: #f4e1e6;
    border-radius: 20px;
}

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #e59ab0, #eba4d5);
    border-radius: 20px;
}

hr {
    border-color: #f1d9df;
}

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

footer {
    visibility: hidden;
}

/* MAXIMIZE REPORT HINT */

@keyframes hintFadeInOut {
    0% { opacity: 0; transform: translate(-50%, 12px); }
    15% { opacity: 1; transform: translate(-50%, 0); }
    75% { opacity: 1; }
    100% { opacity: 0; transform: translate(-50%, -8px); }
}

.exit-hint {
    position: fixed;
    top: 20px;
    left: 50%;
    z-index: 999999;
    padding: 12px 24px;
    background: #3d262e;
    color: #ffffff;
    border: 1px solid #f2a7be;
    border-radius: 12px;
    font-weight: 600;
    animation: hintFadeInOut 4.5s ease forwards;
    pointer-events: none;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def page_heading(kicker, title, subtitle):
    st.markdown(
        f"""
        <div class="page-kicker">{html.escape(kicker)}</div>
        <h1 style="font-size:35px;margin:8px 0;">{html.escape(title)}</h1>
        <p style="color:#99aec9;">{html.escape(subtitle)}</p>
        """,
        unsafe_allow_html=True
    )


def stat_card(icon, label, value, note):
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">{icon}</div>
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
        <div class="stat-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def feature_card(icon, title, description):
    st.markdown(f"""
    <div class="feature-card">
        <div class="feature-icon">{icon}</div>
        <h3>{html.escape(title)}</h3>
        <p>{html.escape(description)}</p>
    </div>
    """, unsafe_allow_html=True)


def get_initials(name):
    parts = name.split()
    return "".join(word[0].upper() for word in parts if word)[:2]

def evaluate_saved_interview(attempt_id):

    attempt = database.get_interview_attempt(attempt_id)

    if not attempt:
        raise ValueError("Interview attempt not found.")

    student_id, role, difficulty, status = attempt

    student = database.get_student(student_id)

    if not student:
        raise ValueError("Student profile not found.")

    rows = database.get_interview_evaluation_data(attempt_id)

    if len(rows) != 20:
        raise ValueError("This test does not contain 20 questions.")

    questions = []

    for row in rows:

        try:
            key_points = json.loads(row[5]) if row[5] else []
        except (ValueError, TypeError):
            key_points = []

        questions.append({
            "id": row[0],
            "question_number": row[1],
            "topic": row[2],
            "question": row[3],
            "model_answer": row[4],
            "key_points": key_points,
            "student_answer": row[6] or ""
        })

    profile = {
        "name": student[1],
        "education": student[2],
        "skills": student[3],
        "interests": student[4],
        "career_goal": student[5]
    }

    evaluations = ai_engine.evaluate_interview_answers(
        profile,
        role,
        difficulty,
        questions
    )

    return database.save_interview_results(
        attempt_id,
        evaluations
    )


# --------------------------------------------------
# ADD PROFILE FORM
# --------------------------------------------------

def add_profile_form():
    st.markdown("### ✦ Create your student profile")
    st.caption("Tell CareerAI about yourself so your career analysis can be personalized.")

    with st.form("add_student_form", clear_on_submit=True):

        st.markdown("#### Personal information")
        name = st.text_input("Full name", placeholder="Enter your full name")

        education = st.selectbox(
            "Current education",
            ["BCA", "BBA", "B.Tech", "B.Sc", "MCA", "Other"]
        )

        st.markdown("#### Your professional interests")
        skills = st.text_area(
            "Current skills",
            placeholder="Python, HTML, CSS, SQL..."
        )

        interests = st.text_area(
            "Areas of interest",
            placeholder="Artificial Intelligence, Web Development..."
        )

        career_goal = st.selectbox(
            "Your target career",
            [
                "AI/ML Engineer",
                "Software Developer",
                "Web Developer",
                "Data Analyst",
                "Cybersecurity Analyst",
                "Other"
            ]
        )

        save = st.form_submit_button(
            "✦ Create My Profile",
            type="primary",
            use_container_width=True
        )

        if save:
            if not (name or "").strip() or not (skills or "").strip() or not (interests or "").strip():
                st.error("Please enter your name, skills and interests.")
            else:
                database.save_student(
                    (name or "").strip(),
                    education,
                    (skills or "").strip(),
                    (interests or "").strip(),
                    career_goal
                )
                st.session_state.show_add = False
                st.success("Your profile has been created successfully!")
                st.rerun()


# --------------------------------------------------
# EDIT PROFILE FORM
# --------------------------------------------------

def edit_profile_form(student):
    st.markdown("### ✎ Edit your profile")
    st.caption("Update your academic and career information.")

    with st.form(f"edit_student_{student[0]}"):

        name = st.text_input("Full name", value=student[1])

        education_options = [
            "BCA", "BBA", "B.Tech", "B.Sc", "MCA", "Other"
        ]

        education_index = (
            education_options.index(student[2])
            if student[2] in education_options else 0
        )

        education = st.selectbox(
            "Education",
            education_options,
            index=education_index
        )

        skills = st.text_area("Skills", value=student[3])
        interests = st.text_area("Interests", value=student[4])

        goals = [
            "AI/ML Engineer",
            "Software Developer",
            "Web Developer",
            "Data Analyst",
            "Cybersecurity Analyst",
            "Other"
        ]

        goal_index = goals.index(student[5]) if student[5] in goals else 0

        career_goal = st.selectbox(
            "Career goal",
            goals,
            index=goal_index
        )

        col1, col2 = st.columns(2)

        with col1:
            save = st.form_submit_button(
                "Save changes",
                type="primary",
                use_container_width=True
            )

        with col2:
            cancel = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )

        if save:
            if not (name or "").strip() or not (skills or "").strip() or not (interests or "").strip():
                st.error("Please complete all required fields.")
            else:
                database.update_student(
                    student[0],
                    (name or "").strip(),
                    education,
                    (skills or "").strip(),
                    (interests or "").strip(),
                    career_goal
                )
                st.session_state.editing_id = None
                st.success("Profile updated successfully!")
                st.rerun()

        if cancel:
            st.session_state.editing_id = None
            st.rerun()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

pages = [
    ("Dashboard", "⌂"),
    ("My Profile", "◉"),
    ("Career Explorer", "✧"),
    ("Skill Analytics", "▥"),
    ("Learning Roadmap", "↗"),
    ("Interview Studio", "◎"),
    ("My Reports", "▤")
]

students = database.get_students()

with st.sidebar:

    st.markdown("""
    <div class="brand-box">
        <div class="brand-symbol">✦</div>
        <div class="brand-title">CareerAI</div>
        <div class="brand-caption">CAREER INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<p style='font-size:10px;letter-spacing:2px;color:#7e94b3;font-weight:800;'>"
        "YOUR WORKSPACE</p>",
        unsafe_allow_html=True
    )

    for page_name, icon in pages:
        active = st.session_state.current_page == page_name

        if st.button(
            f"{icon}     {page_name}",
            key=f"navigation_{page_name}",
            type="primary" if active else "secondary",
            use_container_width=True
        ):
            navigate(page_name)

    st.markdown("---")

    st.markdown(
        "<p style='font-size:10px;letter-spacing:2px;color:#7e94b3;font-weight:800;'>"
        "YOUR ACTIVITY</p>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div style="background:#1c304b;border:1px solid #38516c;
        border-radius:14px;padding:15px;">
            <div style="color:#39e0cc;font-size:11px;font-weight:800;">
                PROFILE DATABASE
            </div>
            <div style="font-size:27px;font-weight:800;color:white;">
                {len(students)}
            </div>
            <div style="font-size:11px;color:#9db1cd;">
                Student profiles saved
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='color:#7289a9;font-size:10px;text-align:center;margin-top:25px;'>"
        "CAREERAI • VERSION 2.0</p>",
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if st.session_state.current_page == "Dashboard":

    students = database.get_students()

    latest_name = students[0][1] if students else "Future Professional"

    st.markdown(f"""
    <div class="hero">
        <div class="hero-label">✦ YOUR CAREER JOURNEY STARTS HERE</div>
        <h1>Turn your potential<br>into your profession.</h1>
        <p>
            Welcome, {html.escape(latest_name)}.
            Explore opportunities, discover your strengths and take
            control of your professional future.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Your career overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        stat_card("◉", "SAVED PROFILES", len(students), "Your student records")

    with c2:
        stat_card("✧", "CAREER MODULES", "04", "Tools for career development")

    with c3:
        stat_card("⌁", "DATABASE STATUS", "ONLINE", "Local storage is ready")

    st.markdown(
        '<div class="section-heading">Explore your workspace</div>',
        unsafe_allow_html=True
    )

    columns = st.columns(3)

    dashboard_actions = [
        ("🎯", "Career Explorer",
         "Explore careers that match your interests.", "Career Explorer"),
        ("📊", "Skill Analytics",
         "Understand your current skill set.", "Skill Analytics"),
        ("🗺️", "Learning Roadmap",
         "Plan your next learning milestones.", "Learning Roadmap"),
        ("👤", "My Profile",
         "Manage your personal career information.", "My Profile"),
        ("🎤", "Interview Studio",
         "Practice for your next job interview.", "Interview Studio"),
        ("📄", "My Reports",
         "Access and download your career reports.", "My Reports")
    ]

    for index, (icon, title, description, destination) in enumerate(dashboard_actions):

        with columns[index % 3]:
            feature_card(icon, title, description)

            if st.button(
                f"Open {title}  →",
                key=f"dashboard_open_{index}",
                use_container_width=True
            ):
                navigate(destination)

    st.markdown(
        '<p style="text-align:center;color:#7288a5;margin-top:30px;font-size:11px;">'
        'CAREERAI · DISCOVER · DEVELOP · ACHIEVE</p>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# MY PROFILE
# --------------------------------------------------

elif st.session_state.current_page == "My Profile":

    page_heading(
        "YOUR PERSONAL SPACE",
        "My Profile",
        "Manage your academic background, interests and career preferences."
    )

    st.write("")

    students = database.get_students()

    top_left, top_right = st.columns([4, 1])

    with top_right:
        if st.button(
            "＋ Add Profile",
            type="primary",
            use_container_width=True
        ):
            st.session_state.show_add = not st.session_state.show_add
            st.session_state.editing_id = None
            st.rerun()

    if st.session_state.show_add:
        with st.container(border=True):
            add_profile_form()

    if st.session_state.editing_id is not None:
        student_to_edit = database.get_student(st.session_state.editing_id)

        if student_to_edit:
            with st.container(border=True):
                edit_profile_form(student_to_edit)

    students = database.get_students()

    st.markdown(
        f'<div class="section-heading">Your saved profiles ({len(students)})</div>',
        unsafe_allow_html=True
    )

    if not students:

        st.markdown("""
        <div class="profile-card" style="text-align:center;padding:45px;">
            <div style="font-size:55px;">👤</div>
            <h2 style="color:white;">Your profile starts here</h2>
            <p style="color:#a1b2ca;">
                Add your student information to begin your personalized career journey.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("＋ Create your first profile", type="primary"):
            st.session_state.show_add = True
            st.rerun()

    else:

        for student in students:

            student_id = student[0]
            initials = get_initials(student[1])
            safe_name = html.escape(student[1])
            safe_education = html.escape(student[2])
            safe_goal = html.escape(student[5])
            safe_skills = html.escape(student[3])
            safe_interests = html.escape(student[4])

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:
                    st.markdown(f"""
                    <div style="display:flex;align-items:center;gap:16px;">
                        <div class="avatar">{initials}</div>
                        <div>
                            <div class="profile-name">{safe_name}</div>
                            <div class="profile-muted">
                                {safe_education} · Student profile #{student_id}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with right:
                    st.markdown(
                        "<div style='color:#39e0cc;font-weight:800;font-size:11px;"
                        "padding-top:10px;'>ACTIVE RECORD</div>",
                        unsafe_allow_html=True
                    )

                st.markdown(
                    f"<div class='profile-label'>CAREER GOAL</div>"
                    f"<div class='profile-value'>🎯 {safe_goal}</div>"
                    f"<div class='profile-label'>SKILLS</div>"
                    f"<div class='profile-value'>{safe_skills}</div>"
                    f"<div class='profile-label'>INTERESTS</div>"
                    f"<div class='profile-value'>{safe_interests}</div>",
                    unsafe_allow_html=True
                )

                edit_col, delete_col = st.columns(2)

                with edit_col:
                    if st.button(
                        "✎ Edit profile",
                        key=f"edit_{student_id}",
                        use_container_width=True
                    ):
                        st.session_state.editing_id = student_id
                        st.session_state.show_add = False
                        st.rerun()

                with delete_col:
                    if st.button(
                        "⌫ Delete profile",
                        key=f"delete_{student_id}",
                        use_container_width=True
                    ):
                        st.session_state.delete_id = student_id
                        st.rerun()

                # Show confirmation after clicking Delete profile
                if st.session_state.delete_id == student_id:
                    st.warning(
                        f"Are you sure you want to delete {student[1]}'s profile? "
                        "This action cannot be undone."
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:
                        if st.button(
                            "Yes, delete permanently",
                            key=f"confirm_delete_{student_id}",
                            type="primary",
                            use_container_width=True
                        ):
                            try:
                                deleted = database.delete_student(student_id)

                                if deleted:
                                    st.session_state.delete_id = None
                                    st.session_state.editing_id = None
                                    st.success("Profile deleted successfully!")
                                    st.rerun()
                                else:
                                    st.error("Profile was not found.")

                            except Exception as e:
                                st.error(f"Unable to delete profile: {e}")

                    with cancel_col:
                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{student_id}",
                            use_container_width=True
                        ):
                            st.session_state.delete_id = None
                            st.rerun()


# --------------------------------------------------
# CAREER EXPLORER
# --------------------------------------------------



# --------------------------------------------------
# CAREER EXPLORER
# --------------------------------------------------

elif st.session_state.current_page == "Career Explorer":

    page_heading(
        "DISCOVER YOUR FUTURE",
        "AI Career Explorer",
        "Select a career and generate a personalized AI report."
    )

    students = database.get_students()

    if not students:
        st.warning("Please create a student profile first.")

        if st.button("Open My Profile", type="primary"):
            navigate("My Profile")

    else:

        # Select student
        student = st.selectbox(
            "Select your student profile",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}",
            key="career_student_select"
        )

        if student is None:
            st.info("No student profile is available.")
            st.stop()

        # Select career using a dropdown
        career_options = [
            "AI/ML Engineer",
            "Software Developer",
            "Data Analyst",
            "Cybersecurity Analyst",
            "Web Developer",
            "App Developer"
        ]

        default_index = (
            career_options.index(student[5])
            if student[5] is not None and student[5] in career_options else 0
        )

        target_role = st.selectbox(
            "Choose your target career",
            career_options,
            index=default_index,
            key="career_target_select"
        )

        st.write("")

        st.markdown(
            f"### 🎯 Your selected career: {target_role}"
        )

        st.caption(
            f"Career analysis will be generated for {student[1]}."
        )

        # Generate AI analysis
        if st.button(
            "✦ Generate My Career Analysis",
            type="primary",
            use_container_width=True
        ):

            profile = {
                "name": student[1],
                "education": student[2],
                "skills": student[3],
                "interests": student[4],
                "career_goal": student[5]
            }

            try:
                with st.spinner(
                    "CareerAI is analysing your profile..."
                ):

                    result = ai_engine.generate_career_analysis(
                        profile,
                        target_role
                    )

                    st.session_state.career_analysis = result
                    st.session_state.analysis_profile = student[0]
                    st.session_state.analysis_career = target_role

            except Exception as error:
                st.error("Unable to generate the career analysis.")
                st.code(str(error))

        # Display generated report
        if (
            st.session_state.get("career_analysis")
            and st.session_state.get("analysis_profile") == student[0]
            and st.session_state.get("analysis_career") == target_role
        ):

            result = st.session_state.career_analysis

            st.divider()

            st.markdown("## ✨ Your Personalized Career Report")

            st.markdown(result)

            profile = {
                "name": student[1],
                "education": student[2],
                "skills": student[3],
                "interests": student[4],
                "career_goal": student[5]
            }

            # Build actual PDF
            pdf_bytes = pdf_generator.create_career_pdf(
                profile,
                target_role,
                result
            )

            st.download_button(
                label="📄 Download Career Report as PDF",
                data=pdf_bytes,
                file_name="CareerAI_Career_Report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )




# --------------------------------------------------
# AI SKILL GAP ANALYSIS
# --------------------------------------------------

elif st.session_state.current_page == "Skill Analytics":

    page_heading(
        "UNDERSTAND YOUR STRENGTHS",
        "AI Skill Gap Analysis",
        "Discover how your current skills match your dream career."
    )

    students = database.get_students()

    if not students:

        st.warning("Create a student profile before starting skill analysis.")

        if st.button("Open My Profile", type="primary"):
            navigate("My Profile")

    else:

        student = st.selectbox(
            "Select student profile",
            students,
            format_func=lambda x: f"{x[1]} · {x[2]}",
            key="gap_student_select"
        )

        if student is None:
            st.warning("The selected student profile is unavailable.")
            st.stop()

        careers = [
            "AI/ML Engineer",
            "Software Developer",
            "Data Analyst",
            "Cybersecurity Analyst",
            "Web Developer",
            "App Developer"
        ]

        default_index = (
            careers.index(student[5])
            if student[5] in careers else 0
        )

        target_role = st.selectbox(
            "Select target career",
            careers,
            index=default_index,
            key="gap_career_select"
        )

        st.divider()

        # Display current student skills
        st.markdown("### Your current skills")

        skills_text = student[3] if isinstance(student[3], str) else ""
        current_skills = [
            skill.strip()
            for skill in skills_text.split(",")
            if skill.strip()
        ]

        if current_skills:
            skill_columns = st.columns(3)

            for index, skill in enumerate(current_skills):
                with skill_columns[index % 3]:
                    st.markdown(f"🔹 **{skill}**")
        else:
            st.info("No skills have been added to this profile.")

        st.write("")

        if st.button(
            "✦ Generate AI Skill Gap Analysis",
            type="primary",
            use_container_width=True
        ):

            profile = {
                "name": student[1],
                "education": student[2],
                "skills": student[3],
                "interests": student[4],
                "career_goal": student[5]
            }

            try:
                with st.spinner(
                    "CareerAI is comparing your skills with career requirements..."
                ):

                    analysis = ai_engine.generate_skill_gap_analysis(
                        profile,
                        target_role
                    )

                    st.session_state.skill_gap_result = analysis
                    st.session_state.skill_gap_student_id = student[0]
                    st.session_state.skill_gap_target = target_role

            except Exception as error:
                st.error("Unable to complete the skill gap analysis.")
                st.code(str(error))

        # Show results only for the currently selected profile and career
        analysis = st.session_state.get("skill_gap_result")

        if (
            analysis
            and st.session_state.get("skill_gap_student_id") == student[0]
            and st.session_state.get("skill_gap_target") == target_role
        ):

            st.divider()

            st.markdown("## ✨ Your AI Skill Assessment")

            score = analysis["readiness_score"]

            # Readiness score
            score_col, strength_col, gap_col = st.columns(3)

            with score_col:
                st.metric("Career Readiness", f"{score}/100")

            with strength_col:
                st.metric(
                    "Existing Strengths",
                    len(analysis.get("strengths", []))
                )

            with gap_col:
                total_gaps = (
                    len(analysis.get("skills_to_improve", []))
                    + len(analysis.get("missing_skills", []))
                )
                st.metric("Skill Gaps Identified", total_gaps)

            st.progress(score / 100)

            st.caption(analysis["readiness_note"])

            st.markdown("### 📌 Personalized Assessment")
            st.write(analysis["summary"])

            # Existing strengths
            st.markdown("### 🟢 Your Existing Strengths")

            strengths = analysis.get("strengths", [])

            if strengths:
                for item in strengths:
                    with st.container(border=True):
                        st.markdown(f"**{item['skill']}**")
                        st.write(item["reason"])
            else:
                st.info("No direct strengths were identified.")

            # Skills to improve
            st.markdown("### 🟡 Skills to Improve")

            improvements = analysis.get("skills_to_improve", [])

            if improvements:
                for item in improvements:
                    with st.container(border=True):
                        st.markdown(
                            f"**{item['skill']}** — {item['priority']} Priority"
                        )
                        st.write(item["reason"])
                        st.info("Recommended action: " + item["action"])
            else:
                st.success("No specific improvement areas identified.")

            # Missing skills
            st.markdown("### 🔴 Missing Skills")

            missing = analysis.get("missing_skills", [])

            if missing:
                for item in missing:
                    with st.container(border=True):
                        st.markdown(
                            f"**{item['skill']}** — {item['priority']} Priority"
                        )
                        st.write(item["reason"])
            else:
                st.success("No additional missing skills identified.")

            # Next steps
            st.markdown("### 🚀 Your Recommended Next Steps")

            for index, action in enumerate(
                analysis.get("next_steps", []), start=1
            ):
                st.markdown(f"**{index}.** {action}")

            # Build PDF report
            report_parts = [
                "# AI Skill Gap Analysis",
                f"## Career Readiness: {score}/100",
                analysis["readiness_note"],
                "## Personalized Assessment",
                analysis["summary"],
                "## Existing Strengths"
            ]

            for item in strengths:
                report_parts.append(
                    f"### {item['skill']}\n{item['reason']}"
                )

            report_parts.append("## Skills to Improve")

            for item in improvements:
                report_parts.append(
                    f"### {item['skill']} - {item['priority']} Priority\n"
                    f"{item['reason']}\n"
                    f"Recommended action: {item['action']}"
                )

            report_parts.append("## Missing Skills")

            for item in missing:
                report_parts.append(
                    f"### {item['skill']} - {item['priority']} Priority\n"
                    f"{item['reason']}"
                )

            report_parts.append("## Recommended Next Steps")

            for index, action in enumerate(
                analysis.get("next_steps", []), start=1
            ):
                report_parts.append(f"{index}. {action}")

            report_text = "\n\n".join(report_parts)

            profile = {
                "name": student[1],
                "education": student[2],
                "skills": student[3],
                "interests": student[4],
                "career_goal": student[5]
            }

            pdf_bytes = pdf_generator.create_career_pdf(
                profile,
                target_role,
                report_text
            )

            st.download_button(
                "📄 Download Skill Gap Analysis PDF",
                data=pdf_bytes,
                file_name="CareerAI_Skill_Gap_Analysis.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

            st.caption(
                "The readiness score is an AI-generated estimate based "
                "on the profile, not a validated employability score."
            )

# --------------------------------------------------
# LEARNING ROADMAP
# --------------------------------------------------

elif st.session_state.current_page == "Learning Roadmap":

    page_heading(
        "YOUR PATH TO GROWTH",
        "Learning Roadmap",
        "Track your progress through the important stages of career preparation."
    )

    stages = [
        ("01", "Foundation", "Understand the basics of your selected career."),
        ("02", "Core technical skills", "Learn the programming languages and tools you need."),
        ("03", "Practical projects", "Build projects to apply your knowledge."),
        ("04", "Portfolio development", "Showcase your projects and achievements."),
        ("05", "Interview preparation", "Prepare your resume and practise interviews.")
    ]

    completed = 0

    for number, title, description in stages:

        with st.container(border=True):

            col1, col2 = st.columns([1, 5])

            with col1:
                st.markdown(
                    f"<h2 style='color:#39e0cc;font-size:27px;'>{number}</h2>",
                    unsafe_allow_html=True
                )

            with col2:
                checked = st.checkbox(
                    f" {title}",
                    key=f"roadmap_{number}"
                )

                st.caption(description)

                if checked:
                    completed += 1

    progress = completed / len(stages)

    st.divider()

    st.subheader("Your learning progress")
    st.progress(progress)

    st.metric("Milestones completed", f"{completed}/{len(stages)}")

    st.caption(
        "Progress is currently kept in your Streamlit session. "
        "We can add permanent roadmap storage later."
    )



# --------------------------------------------------
# AI INTERVIEW STUDIO WITH SCOREBOARD
# --------------------------------------------------

elif st.session_state.current_page == "Interview Studio":

    page_heading(
        "TEST YOUR KNOWLEDGE",
        "AI Interview Studio",
        "Practice, evaluate your answers and improve your interview skills."
    )

    students = database.get_students()

    if not students:

        st.warning("Please create a student profile first.")

        if st.button("Open My Profile", type="primary"):
            navigate("My Profile")

    else:

        # ==========================================
        # DISPLAY THE LATEST SUBMITTED TEST
        # ==========================================

        last_attempt_id = st.session_state.get(
            "last_submitted_attempt_id"
        )

        if last_attempt_id:

            summary = database.get_interview_attempt_result(
                last_attempt_id
            )

            if summary:

                (
                    attempt_id,
                    student_id,
                    role,
                    difficulty,
                    status,
                    score,
                    correct,
                    wrong,
                    unanswered,
                    created_at
                ) = summary

                st.divider()
                st.markdown("## 🏆 Interview Results")

                student = database.get_student(student_id)

                if student:
                    st.write(
                        f"**Student:** {student[1]} | "
                        f"**Career:** {role} | "
                        f"**Level:** {difficulty}"
                    )

                st.caption(f"Test date: {created_at}")

                # ==================================
                # RETRY EVALUATION IF IT FAILED
                # ==================================

                if status == "submitted":

                    st.warning(
                        "Your answers are saved, but AI evaluation "
                        "has not finished."
                    )

                    previous_error = st.session_state.get(
                        "interview_eval_error"
                    )

                    if previous_error:
                        st.error(previous_error)

                    if st.button(
                        "🔄 Retry AI Evaluation",
                        type="primary",
                        use_container_width=True
                    ):

                        try:

                            with st.spinner(
                                "CareerAI is evaluating your answers..."
                            ):
                                evaluate_saved_interview(attempt_id)

                            st.session_state.interview_eval_error = None
                            st.rerun()

                        except Exception as error:
                            st.session_state.interview_eval_error = str(error)
                            st.error(
                                "Evaluation failed. Your answers remain saved."
                            )

                # ==================================
                # SCOREBOARD
                # ==================================

                elif status == "evaluated":

                    percentage = round((score / 20) * 100)

                    score_col, correct_col, wrong_col, blank_col = (
                        st.columns(4)
                    )

                    with score_col:
                        st.metric(
                            "FINAL SCORE",
                            f"{score}/20"
                        )

                    with correct_col:
                        st.metric(
                            "CORRECT",
                            correct
                        )

                    with wrong_col:
                        st.metric(
                            "INCORRECT",
                            wrong
                        )

                    with blank_col:
                        st.metric(
                            "UNANSWERED",
                            unanswered
                        )

                    st.markdown("### Your interview performance")

                    st.progress(
                        percentage / 100,
                        text=f"Accuracy: {percentage}%"
                    )

                    if percentage >= 80:
                        st.success(
                            "Excellent performance! Keep practising "
                            "to strengthen your technical knowledge."
                        )
                    elif percentage >= 60:
                        st.info(
                            "Good effort. Review the incorrect answers "
                            "and continue practising."
                        )
                    else:
                        st.warning(
                            "There is room for improvement. Review the "
                            "explanations and practise the weak topics."
                        )

                    # ==================================
                    # RIGHT / WRONG QUESTION TABLE
                    # ==================================

                    st.markdown("### 📊 Question-wise results")

                    result_rows = sorted(
                        database.get_interview_results(attempt_id),
                        key=lambda row: int(row[1])
                    )

                    table_data = []

                    for row in result_rows:

                        (
                            question_id,
                            number,
                            topic,
                            question_text,
                            model_answer,
                            student_answer,
                            is_correct,
                            feedback
                        ) = row

                        if is_correct == 1:
                            result_label = "Correct"
                        elif is_correct == 0 and student_answer.strip():
                            result_label = "Incorrect"
                        else:
                            result_label = "Unanswered"

                        table_data.append({
                            "Question": number,
                            "Topic": topic,
                            "Result": result_label,
                            "Marks": 1 if is_correct == 1 else 0
                        })

                    st.dataframe(
                        pd.DataFrame(table_data),
                        use_container_width=True,
                        hide_index=True
                    )

                    st.markdown(
                        """
                        <div class="exit-hint">
                            Press Esc to exit
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    # ==================================
                    # DETAILED ANSWER REVIEW
                    # ==================================

                    st.divider()

                    st.markdown("## 📝 Detailed Answer Review")

                    st.caption(
                        "Review every question, your submitted answer, "
                        "the expected answer and Career AI's feedback."
                    )

                    for row in result_rows:

                        (
                            question_id,
                            number,
                            topic,
                            question_text,
                            model_answer,
                            student_answer,
                            is_correct,
                            feedback
                        ) = row

                        if is_correct == 1:
                            label = "✅ Correct"
                        elif student_answer.strip():
                            label = "❌ Incorrect"
                        else:
                            label = "⚪ Unanswered"

                        with st.expander(
                            f"Question {number} · {topic} · {label}"
                        ):

                            st.markdown("**Question**")
                            st.write(question_text)

                            st.markdown("**Your answer**")

                            if is_correct == 1:
                                st.success(student_answer)

                            elif student_answer.strip():
                                st.error(student_answer)

                            else:
                                st.warning(
                                    "No answer was submitted."
                                )

                            st.markdown("**Correct / Model answer**")
                            st.info(model_answer)

                            st.markdown("**AI evaluation and feedback**")
                            st.write(feedback)

                    st.divider()

                    st.caption(
                        "Each correctly answered question earns one mark. "
                        "AI evaluation is based on the question's model "
                        "answer and evaluation points."
                    )

                else:
                    st.info(
                        "This interview attempt is not ready for review."
                    )

            st.divider()

        # ==========================================
        # ACTIVE INTERVIEW CHECK
        # ==========================================

        active_id = st.session_state.get(
            "active_interview_attempt_id"
        )

        active_attempt = (
            database.get_interview_attempt(active_id)
            if active_id else None
        )

        if active_id and (
            not active_attempt or active_attempt[3] != "generated"
        ):
            st.session_state.pop(
                "active_interview_attempt_id", None
            )
            active_id = None
            active_attempt = None

        # ==========================================
        # GENERATE A NEW TEST
        # ==========================================

        if not active_attempt:

            st.markdown("## ✦ Start a New Interview")

            st.caption(
                "Create a fresh set of 20 AI-generated questions."
            )

            student = st.selectbox(
                "Select student profile",
                students,
                format_func=lambda x: f"{x[1]} · {x[2]}",
                key="interview_student_select"
            )

            careers = [
                "AI/ML Engineer",
                "Software Developer",
                "Data Analyst",
                "Cybersecurity Analyst",
                "Web Developer",
                "App Developer"
            ]

            default_index = (
                careers.index(student[5])
                if student is not None and student[5] in careers else 0
            )

            role = st.selectbox(
                "Select interview career",
                careers,
                index=default_index,
                key="interview_role_select"
            )

            difficulty = st.selectbox(
                "Select difficulty level",
                ["Beginner", "Intermediate", "Advanced"],
                key="interview_difficulty_select"
            )

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric("Questions", "20")

            with c2:
                st.metric("Difficulty", difficulty)

            with c3:
                st.metric("Maximum marks", "20")

            if st.button(
                "✦ Generate My Interview Test",
                type="primary",
                use_container_width=True
            ) and student is not None:

                profile = {
                    "name": student[1],
                    "education": student[2],
                    "skills": student[3],
                    "interests": student[4],
                    "career_goal": student[5]
                }

                try:

                    with st.spinner(
                        "Career AI is preparing your fresh interview questions..."
                    ):

                        history = database.get_interview_question_history(
                            student[0],
                            role,
                            difficulty
                        )

                        questions = ai_engine.generate_interview_questions(
                            profile,
                            role,
                            difficulty,
                            history
                        )

                        new_attempt_id = database.save_interview_attempt(
                            student[0],
                            role,
                            difficulty,
                            questions
                        )

                        st.session_state.active_interview_attempt_id = (
                            new_attempt_id
                        )

                        st.session_state.pop(
                            "last_submitted_attempt_id", None
                        )

                        st.session_state.pop(
                            "interview_eval_error", None
                        )

                        st.rerun()

                except Exception as error:
                    st.error("Unable to generate your interview test.")
                    st.code(str(error))

        # ==========================================
        # DISPLAY THE QUESTIONS
        # ==========================================

        else:

            attempt_id = active_id

            student_id, role, difficulty, status = active_attempt

            questions = database.get_interview_questions(attempt_id)

            st.markdown("## ✦ Your Interview Test")

            student = database.get_student(student_id)

            if student:
                st.write(
                    f"**Student:** {student[1]} | "
                    f"**Career:** {role} | "
                    f"**Level:** {difficulty}"
                )

            st.info(
                "Answer all questions before submitting. "
                "Correct answers will be shown after evaluation."
            )

            if len(questions) != 20:

                st.error("This test does not contain 20 questions.")

            else:

                with st.form(f"interview_form_{attempt_id}"):

                    for question_id, number, topic, question_text in questions:

                        with st.container(border=True):

                            st.markdown(
                                f"### Question {number} of 20"
                            )

                            st.caption(f"Topic: {topic}")

                            st.write(question_text)

                            st.text_area(
                                "Your answer",
                                key=(
                                    f"interview_answer_{attempt_id}_"
                                    f"{question_id}"
                                ),
                                placeholder="Write your answer here...",
                                height=110
                            )

                    submit_test = st.form_submit_button(
                        "Submit and Evaluate My Test",
                        type="primary",
                        use_container_width=True
                    )

                if submit_test:

                    answers = {}

                    for question_id, number, topic, question_text in questions:

                        answer_key = (
                            f"interview_answer_{attempt_id}_{question_id}"
                        )

                        answer = st.session_state.get(
                            answer_key, ""
                        )

                        answers[question_id] = answer.strip()

                    database.save_interview_answers(
                        attempt_id,
                        answers
                    )

                    # Preserve the attempt for results/retry.
                    st.session_state.pop(
                        "active_interview_attempt_id", None
                    )

                    st.session_state.last_submitted_attempt_id = (
                        attempt_id
                    )

                    try:

                        with st.spinner(
                            "Career AI is evaluating your 20 answers..."
                        ):
                            evaluate_saved_interview(attempt_id)

                        st.session_state.interview_eval_error = None

                    except Exception as error:

                        st.session_state.interview_eval_error = str(error)

                    st.rerun()






# --------------------------------------------------
# MY REPORTS
# --------------------------------------------------

elif st.session_state.current_page == "My Reports":

    page_heading(
        "YOUR CAREER DOCUMENTS",
        "My Reports",
        "Download your student profile as a formatted PDF."
    )

    students = database.get_students()

    if students:

        student = st.selectbox(
            "Select student profile",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}",
            key="report_student_select"
        )

        assert student is not None

        profile = {
            "name": student[1],
            "education": student[2],
            "skills": student[3],
            "interests": student[4],
            "career_goal": student[5]
        }

        report_text = f"""
## Student Profile Summary

### Academic Background
{student[2]}

### Current Skills
{student[3]}

### Areas of Interest
{student[4]}

### Career Goal
{student[5]}

This document contains the student's saved profile information.
Personalized AI career recommendations can be added to the
complete career analysis report.
"""

        pdf_bytes = pdf_generator.create_career_pdf(
            profile,
            student[5],
            report_text
        )

        st.markdown("### 📄 Your Student Report")

        st.info(
            "Your PDF includes your education, skills, interests "
            "and selected career goal."
        )

        st.download_button(
            "⬇ Download Student Profile PDF",
            data=pdf_bytes,
            file_name="CareerAI_Student_Profile.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

    else:
        st.warning("Create a student profile first.")
