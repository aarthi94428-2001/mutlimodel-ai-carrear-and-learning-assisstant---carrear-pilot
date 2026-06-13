"""
Multimodal AI Career & Learning Assistant
Streamlit dashboard — resume analysis, job matching, RAG, and more.
"""

import streamlit as st
import hashlib

from src.ats_scorer import score_ats
from src.career_advisor import recommend_career
from src.course_recommender import recommend_courses
from src.demo_data import get_sample_job, get_sample_resume, get_sample_study_notes
from src.document_parser import extract_pdf_text
from src.interview_questions import generate_interview_questions
from src.job_matcher import match_job
from src.gemini_service import is_configured
from src.rag_chatbot import KnowledgeBase
from src.resume_analyzer import analyze_resume
from src.resume_parser import extract_resume_text
from src.roadmap_generator import generate_roadmap
from src.skill_gap import analyze_skill_gap

if 'setup_done' not in st.session_state:
    st.set_page_config(
        page_title="Career Pilot",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.session_state.setup_done = True

CUSTOM_STYLE = r'''
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  color-scheme: dark;
}
html, body {
  background: #0F172A;
  color: #FFFFFF;
}
* {
  font-family: 'Inter', sans-serif;
  transition: all 0.2s ease-in-out;
}

[data-testid='stAppViewContainer'] {
  background: #0A0F1F;
}

section.main > div.block-container {
  padding-top: 1.5rem;
  padding-right: 1.5rem;
  padding-left: 1.5rem;
  padding-bottom: 2rem;
}

#MainMenu, header, footer, [data-testid='stToolbar'] {
  visibility: hidden;
  height: 0;
  overflow: hidden;
}
.stButton>button,
button[kind='primary'] {
  background: linear-gradient(135deg, #00E5FF 0%, #7C3AED 100%) !important;
  color: #FFFFFF !important;
  border: none !important;
  box-shadow: 0 15px 35px rgba(0, 229, 255, 0.25);
  border-radius: 999px !important;
  padding: 0.95rem 1.8rem !important;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.stButton>button:hover,
button[kind='primary']:hover {
  transform: translateY(-1px);
  box-shadow: 0 20px 40px rgba(0, 229, 255, 0.35);
}

.stTextInput>div>input,
.stTextArea>div>textarea,
.stSelectbox>div>div,
.stNumberInput>div>input {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  color: #FFFFFF !important;
  border-radius: 18px !important;
}

.stMarkdown h1 { font-size: 32px !important; font-weight: 700 !important; color: var(--text-main) !important; }
.stMarkdown h2 { font-size: 24px !important; font-weight: 600 !important; color: var(--text-main) !important; }
.stMarkdown h3 { font-size: 18px !important; font-weight: 500 !important; color: var(--text-main) !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
  color: #FFFFFF !important;
}
.stMarkdown p, .stMarkdown li, .stMarkdown span {
  color: #E2E8F0 !important;
  font-size: 14.5px !important;
}
.stSidebar {
  background: rgba(17, 24, 39, 0.96) !important;
  border-right: 1px solid rgba(255,255,255,0.08) !important;
}

.sidebar-card,
.premium-card,
.upload-card,
.result-card,
.chat-card,
.timeline-card {
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  padding: 1.5rem;
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.30);
  backdrop-filter: blur(18px);
  margin-bottom: 1.5rem;
}

.sidebar-brand {
  padding: 1.3rem 1rem 1.5rem;
  border-radius: 24px;
  background: linear-gradient(180deg, rgba(0, 229, 255, 0.12), rgba(124, 58, 237, 0.08));
  border: 1px solid rgba(255,255,255,0.08);
  margin-bottom: 1.5rem;
}
.sidebar-brand h1 {
  margin: 0;
  font-size: 1.5rem;
  letter-spacing: 0.05em;
}
.sidebar-brand p {
  margin-top: 0.25rem;
  font-size: 0.85rem;
  color: var(--text-muted);
}
.profile-card {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 22px;
  padding: 1rem;
  margin-bottom: 1.5rem;
}
.profile-avatar {
  width: 40px;
  height: 40px;
  border-radius: 14px;
  background: #3B82F6;
  display: grid;
  place-items: center;
  font-weight: 700;
  color: #FFFFFF;
  font-size: 1.2rem;
}
.profile-meta {
  color: #F8FAFC;
}
.profile-meta strong {
  display: block;
  font-size: 0.85rem;
}
.profile-meta span {
  color: #94A3B8;
  font-size: 0.75rem;
}
.nav-pill {
    padding: 0.6rem 1rem;
    border-radius: 12px;
    margin-bottom: 5px;
    color: #94A3B8;
    border: 1px solid transparent;
}
.nav-pill.active {
    background: rgba(59, 130, 246, 0.1);
    color: #3B82F6;
    border-color: rgba(59, 130, 246, 0.2);
}
.nav-pill:hover {
    background: rgba(255, 255, 255, 0.05);
    color: #FFFFFF;
}
.card-title {
  font-size: 1.05rem;
  font-weight: 700;
  margin-bottom: 0.65rem;
}
.card-subtitle {
  color: #94A3B8;
  font-size: 0.8rem;
  margin-bottom: 1rem;
}
.hero-panel {
  background: rgba(30, 41, 59, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 30px;
  padding: 2rem;
  margin-bottom: 1.8rem;
  box-shadow: 0 30px 70px rgba(0, 0, 0, 0.28);
}
.hero-title {
  font-size: clamp(2.8rem, 4vw, 4.5rem);
  font-weight: 800;
  line-height: 1.02;
  background: linear-gradient(90deg, #00f2ff, #00ff88, #7C3AED, #FF4FD8, #00f2ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-size: 200% auto;
  animation: shimmer 3s linear infinite;
  filter: drop-shadow(0 0 12px rgba(0, 229, 255, 0.45));
}
@keyframes shimmer {
  0% { background-position: 0% center; }
  100% { background-position: 200% center; }
}
.hero-copy {
  color: #CBD5E1;
  font-size: 1.05rem;
  max-width: 860px;
  margin-top: 1rem;
}
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.8rem 1rem;
  border-radius: 999px;
  background: rgba(0, 229, 255, 0.08);
  color: #E0F7FF;
  margin-top: 1.5rem;
  font-size: 0.9rem;
}
.hero-footnote {
  margin-top: 2rem;
  color: #94A3B8;
}
.kpi-pill {
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 1rem 1.2rem;
  border-radius: 22px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  margin-bottom: 1rem;
}
.kpi-pill strong {
  font-size: 0.875rem;
  color: var(--text-main);
}
.kpi-pill span {
  color: #00E5FF;
  font-weight: 600;
}
.upload-card {
  display: grid;
  gap: 1rem;
  padding: 1.5rem;
  min-height: 260px;
  border: 1px dashed rgba(0, 229, 255, 0.40);
  text-align: center;
  transition: all 0.2s;
}
.upload-card:hover { 
  border-color: #7C3AED;
  box-shadow: 0 26px 45px rgba(124, 58, 237, 0.18);
}
.upload-card h3 {
  margin: 0;
}
.upload-card p {
  color: #94A3B8;
}

.result-card {
  border-left: 4px solid var(--primary);
}
.result-card h3 {
  margin-top: 0;
  font-size: 1rem;
  margin-bottom: 0.75rem;
}

[data-testid="stMetricValue"] {
  font-size: 1.5rem !important;
  font-weight: 700 !important;
  color: var(--text-main) !important;
}
[data-testid="stMetricLabel"] {
  font-size: 0.85rem !important;
}

.chat-card {
  border: 1px solid var(--border);
  border-radius: 12px;
}

.stChatMessage>div {
  border-radius: 8px !important;
  background: var(--glass-bg) !important;
  border: 1px solid var(--border) !important;
}

/* Lucide Icon Support */
.icon-label {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.nav-item {
    padding: 0.6rem 1rem;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
    color: var(--text-muted);
    display: flex;
    align-items: center;
    gap: 12px;
    text-decoration: none;
    margin-bottom: 4px;
}
.nav-item:hover {
    background: rgba(255,255,255,0.05);
    color: var(--text-main);
}
.nav-item-active {
    background: rgba(59, 130, 246, 0.1);
    color: var(--primary);
    border-left: 3px solid var(--primary);
}

.auth-container {
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(18px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  padding: 2.5rem;
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.40);
  margin: 2rem auto;
  max-width: 500px;
}

</style>
<script src="https://unpkg.com/lucide@latest"></script>
<script>
  window.addEventListener('DOMContentLoaded', (event) => {
    lucide.createIcons();
  });
</script>
'''

st.markdown(CUSTOM_STYLE, unsafe_allow_html=True)


# --- AUTHENTICATION UTILS ---
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def init_session_state() -> None:
    defaults = {
        "resume_text": "",
        "job_text": "",
        "resume_analysis": "",
        "kb": KnowledgeBase(),
        "chat_history": [],
        "gemini_api_key": "",
        "authenticated": False,
        "user": None,
        "page": "home",
        "auth_flow": "login",
        "users": {"admin@talentforge.ai": {"password": hash_password("admin123"), "name": "System Admin"}}
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

def load_demo_data() -> int:
    st.session_state.resume_text = get_sample_resume()
    st.session_state.job_text = get_sample_job()
    n = st.session_state.kb.build_from_text(get_sample_study_notes(), "demo_notes")
    st.session_state.chat_history = []
    return n

# --- AUTH PAGES ---
def page_login():
    st.markdown("<div style='text-align: center; padding-top: 5vh;'><h1 class='hero-title'>Career Pilot</h1></div>", unsafe_allow_html=True)
    st.markdown("<div class='auth-container'>", unsafe_allow_html=True)
    st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h3 style='margin-top: 10px; color: #E2E8F0;'>Welcome Back</h3>
            <p style='color:#94A3B8'>Login to access your AI Career Navigator</p>
        </div>
    """, unsafe_allow_html=True)
    
    email = st.text_input("Email Address", placeholder="name@company.com")
    password = st.text_input("Password", type="password", placeholder="••••••••")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Login", type="primary", use_container_width=True):
            if email in st.session_state.users and st.session_state.users[email]["password"] == hash_password(password):
                st.session_state.authenticated = True
                st.session_state.user = st.session_state.users[email]
                st.rerun()
            else:
                st.error("Invalid credentials")
    with col2:
        if st.button("Create Account", use_container_width=True):
            st.session_state.auth_flow = "signup"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

def page_signup():
    st.markdown("<div style='text-align: center; padding-top: 5vh;'><h1 class='hero-title'>Career Pilot</h1></div>", unsafe_allow_html=True)
    st.markdown("<div class='auth-container'>", unsafe_allow_html=True)
    st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h3 style='margin-top: 10px; color: #E2E8F0;'>Get Started</h3>
            <p style='color:#94A3B8'>Create your professional account</p>
        </div>
    """, unsafe_allow_html=True)
    
    name = st.text_input("Full Name", placeholder="John Doe")
    email = st.text_input("Email Address", placeholder="john@example.com")
    password = st.text_input("Password", type="password", placeholder="••••••••")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Sign Up", type="primary", use_container_width=True):
            if not name or not email or not password:
                st.warning("Please fill all fields")
            elif email in st.session_state.users:
                st.error("User already exists")
            else:
                st.session_state.users[email] = {
                    "password": hash_password(password),
                    "name": name,
                    "role": "Member"
                }
                st.success("Account created! Please login.")
                st.session_state.auth_flow = "login"
                st.rerun()
    with col2:
        if st.button("Back to Login", use_container_width=True):
            st.session_state.auth_flow = "login"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

def sidebar() -> None:
    st.sidebar.markdown(
        """
        <div class='sidebar-brand'>
            <h1>Career Pilot</h1>
            <p>Your AI Career Navigator</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    user = st.session_state.user
    avatar_char = user["name"][0] if user else "A"
    user_name = user["name"] if user else "AI Assistant"

    st.sidebar.markdown(
        f"""
        <div class='profile-card'>
            <div class='profile-avatar'>{avatar_char}</div>
            <div class='profile-meta'>
                <strong>{user_name}</strong>
                <span>Pro Member</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_items = [
        ("🚀 Home", "home"),
        ("📊 Dashboard", "dashboard"),
        ("📄 Resume Analysis", "resume"),
        ("✅ ATS Score", "ats"),
        ("💼 Job Match", "job_match"),
        ("🔍 Skill Gap", "skill_gap"),
        ("📚 Courses", "courses"),
        ("🗺️ Learning Roadmap", "roadmap"),
        ("🎤 Interview Questions", "interview"),
        ("💬 Study Q&A", "rag"),
        ("🎯 Career Strategy", "career"),
        ("📋 Full Report", "full_report"),
        ("🔓 Logout", "logout"),
    ]
    for label, key in nav_items:
        is_active = st.session_state.get("page", "home") == key
        if st.sidebar.button(
            label, 
            key=f"nav_{key}", 
            use_container_width=True, 
            type="primary" if is_active else "secondary"
        ):
            st.session_state.page = key
            st.rerun()

    st.sidebar.markdown("<div style='margin-top: 2rem; font-weight: 600; font-size: 0.85rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 1rem;'>API CONFIGURATION</div>", unsafe_allow_html=True)
    st.session_state.gemini_api_key = st.sidebar.text_input(
        "API key",
        value=st.session_state.get("gemini_api_key", ""),
        type="password",
        placeholder="Paste your Gemini API key here",
        label_visibility="collapsed"
    )

    if is_configured():
        st.sidebar.markdown("<p style='color: #10B981; font-size: 0.8rem; margin: 0.5rem 0;'>● System Status: Online</p>", unsafe_allow_html=True)
    else:
        st.sidebar.markdown("<p style='color: #F59E0B; font-size: 0.8rem; margin: 0.5rem 0;'>○ System Status: Key Required</p>", unsafe_allow_html=True)
        
    if st.sidebar.button("Load demo data", use_container_width=True):
        chunks = load_demo_data()
        st.sidebar.success(f"Demo loaded ({chunks} study chunks indexed)")
        st.rerun()
    st.sidebar.markdown("<div class='sidebar-card'>", unsafe_allow_html=True)
    st.sidebar.markdown("<div class='card-title'>Quick stats</div>", unsafe_allow_html=True)
    st.sidebar.metric("Resume chars", len(st.session_state.resume_text))
    st.sidebar.metric("Job desc chars", len(st.session_state.job_text))
    st.sidebar.metric(
        "Study chunks",
        len(st.session_state.kb.chunks) if st.session_state.kb.is_ready() else 0,
    )
    st.sidebar.markdown("</div>", unsafe_allow_html=True)

def run_ai(action_label: str, fn, *args, result_key: str | None = None):
    if not is_configured():
        st.error("Add your Gemini API key in the sidebar or `.env` file.")
        return
    with st.spinner(action_label):
        try:
            result = fn(*args)
            if result_key:
                st.session_state[result_key] = result
            return result
        except Exception as e:
            st.error(f"Error: {e}")
            return None

def page_home() -> None:
    st.markdown(
        f"""
        <div class='hero-panel'>
            <div class='hero-title'>
                Build your career with smarter AI intelligence.
            </div>
            <div class='hero-copy'>
                Launch a premium AI workspace for resume analysis, job matching, skill gap planning, learning roadmaps, interview prep, and PDF-powered knowledge search.
            </div>
            <div class='hero-badge'>
                🚀 Professional AI SaaS experience for career growth
            </div>
            <div class='hero-footnote'>
                Premium enterprise UI with polished cards, soft shadows, glassmorphism, and modern interactions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
            <div class='upload-card'>
                <h3>Resume upload</h3>
                <p>Drag & drop your resume or upload a PDF / DOCX file. Designed for instant parsing and analysis.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        resume_file = st.file_uploader("Resume", type=["pdf", "docx"], label_visibility="collapsed")
    if resume_file:
        try:
            text = extract_resume_text(resume_file.name, resume_file.read())
            st.session_state.resume_text = text
            st.success(f"Loaded {len(text):,} characters")
            with st.expander("Preview extracted text"):
                st.text(text[:3000] + ("..." if len(text) > 3000 else ""))
        except Exception as e:
            st.error(str(e))
    with c2:
        st.markdown(
            """
            <div class='upload-card'>
                <h3>Job description</h3>
                <p>Upload a job description PDF or document for instant job matching and analysis.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        job_file = st.file_uploader("Job description", type=["pdf", "docx"], label_visibility="collapsed")
    if job_file:
        try:
            text = extract_resume_text(job_file.name, job_file.read())
            st.session_state.job_text = text
            st.success(f"Loaded {len(text):,} characters")
            with st.expander("Preview extracted text"):
                st.text(text[:3000] + ("..." if len(text) > 3000 else ""))
        except Exception as e:
            st.error(str(e))
    with c3:
        st.markdown(
            """
            <div class='upload-card'>
                <h3>Study materials</h3>
                <p>Upload PDF notes to build a searchable knowledge base for 1:1 study Q&A.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        study_files = st.file_uploader(
            "Study materials", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed"
        )
        if study_files and st.button("Build knowledge base", type="primary"):
            if not is_configured():
                st.stop()
            combined = []
            for f in study_files:
                try:
                    combined.append(extract_pdf_text(f.read()))
                except Exception as e:
                    st.warning(f"Skipped {f.name}: {e}")
            full_text = "\n\n".join(combined)
            n = st.session_state.kb.build_from_text(full_text, source_name="study_materials")
            st.success(f"Indexed {n} text chunks from {len(study_files)} file(s)")

def tab_resume() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Resume analysis</div></div>", unsafe_allow_html=True)
    if not st.session_state.resume_text:
        st.info("Upload a resume on the Home page.")
        return
    if st.button("Analyze resume", type="primary"):
        result = run_ai("Analyzing resume...", analyze_resume, st.session_state.resume_text)
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)

def tab_ats() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>ATS resume score</div></div>", unsafe_allow_html=True)
    if not st.session_state.resume_text:
        st.info("Upload a resume on the Home page.")
        return
    if st.button("Calculate ATS score", type="primary"):
        result = run_ai(
            "Scoring resume...",
            score_ats,
            st.session_state.resume_text,
            st.session_state.job_text,
        )
        if result:
            st.markdown(f"<div classt='result-card'>{result}</div>", unsafe_allow_html=True)

def tab_job_match() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Job match</div></div>", unsafe_allow_html=True)
    if not st.session_state.resume_text:
        st.info("Upload a resume on the Home page.")
        return
    if not st.session_state.job_text:
        st.info("Add a job description on the Home page.")
        return
    if st.button("Compare resume vs job", type="primary"):
        result = run_ai(
            "Matching skills...",
            match_job,
            st.session_state.resume_text,
            st.session_state.job_text,
        )
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)

def tab_skill_gap() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Skill gap analysis</div></div>", unsafe_allow_html=True)
    role = st.text_input("Target role", value="AI Engineer")
    skills = st.text_area(
        "Current skills (auto-filled from resume if empty)",
        value=st.session_state.resume_text[:2000] if st.session_state.resume_text else "",
        height=120,
    )
    if st.button("Analyze gaps", type="primary"):
        result = run_ai(
            "Analyzing skill gaps...",
            analyze_skill_gap,
            role,
            skills or st.session_state.resume_text,
            st.session_state.job_text,
        )
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)
def tab_courses() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Course recommendations</div></div>", unsafe_allow_html=True)
    skills = st.text_input(
        "Skills to learn (comma-separated)",
        value="TensorFlow, Docker, AWS, PyTorch",
    )
    if st.button("Recommend courses", type="primary"):
        result = run_ai("Finding courses...", recommend_courses, skills)
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)
def tab_roadmap() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Learning roadmap</div></div>", unsafe_allow_html=True)
    goal = st.text_input("Goal role", value="AI Engineer")
    current = st.text_area("Current skills", value="Python, SQL, Machine Learning", height=80)
    missing = st.text_input("Skills to acquire (optional)", value="")
    duration = st.selectbox("Duration", ["1-month", "3-month", "6-month"])
    if st.button("Generate roadmap", type="primary"):
        result = run_ai(
            "Building roadmap...",
            generate_roadmap,
            goal,
            current,
            missing,
            duration,
        )
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)
def tab_interview() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Interview questions</div></div>", unsafe_allow_html=True)
    role = st.text_input("Role", value="AI Engineer")
    level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
    focus = st.text_input("Focus areas", value="ML, deep learning, Python")
    count = st.slider("Number of questions", 10, 30, 15)
    if st.button("Generate questions", type="primary"):
        result = run_ai(
            "Generating questions...",
            generate_interview_questions,
            role,
            level,
            focus,
            count,
        )
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)

def tab_rag() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Study material Q&A (RAG)</div></div>", unsafe_allow_html=True)
    if not st.session_state.kb.is_ready():
        st.info("Upload PDFs and click **Build knowledge base** on the Home page.")
        return
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("Retrieved context"):
                    for i, chunk in enumerate(msg["sources"], 1):
                        st.caption(f"Chunk {i}")
                        st.text(chunk[:500] + ("..." if len(chunk) > 500 else ""))
    question = st.chat_input("Query documentation...")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching materials..."):
                try:
                    answer, sources = st.session_state.kb.ask(question)
                    st.markdown(answer)
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": answer, "sources": sources}
                    )
                except Exception as e:
                    st.error(str(e))


def tab_career() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Career Strategy</div></div>", unsafe_allow_html=True)
    role = st.text_input("Target role", value="AI Engineer", key="career_role")
    if not st.session_state.resume_text:
        st.info("Upload a resume or load demo data from Home / sidebar.")
        return
    if st.button("Get career advice", type="primary"):
        result = run_ai(
            "Generating career recommendations...",
            recommend_career,
            st.session_state.resume_text,
            st.session_state.job_text,
            role,
        )
        if result:
            st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)
def tab_full_report() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Full career report</div><div class='card-subtitle'>Complete analysis, alignment, and strategic planning.</div></div>", unsafe_allow_html=True)
    role = st.text_input("Target role", value="AI Engineer", key="report_role")
    if not st.session_state.resume_text:
        st.info("Upload a resume or load demo data first.")
        return
    if st.button("Generate full report", type="primary"):
        if not is_configured():
            st.error("Add your Gemini API key in the sidebar or `.env` file.")
            return
        sections = [
            ("Resume analysis", analyze_resume, (st.session_state.resume_text,)),
            ("Job match", match_job, (st.session_state.resume_text, st.session_state.job_text or "General AI role")),
            ("Skill gap", analyze_skill_gap, (role, st.session_state.resume_text, st.session_state.job_text)),
            ("Learning roadmap", generate_roadmap, (role, st.session_state.resume_text[:1500], "", "3-month")),
            ("Career advice", recommend_career, (st.session_state.resume_text, st.session_state.job_text, role)),
        ]
        if st.session_state.job_text:
            sections.insert(2, ("ATS score", score_ats, (st.session_state.resume_text, st.session_state.job_text)))
        for title, fn, args in sections:
            st.subheader(title)
            result = run_ai(f"Running {title.lower()}...", fn, *args)
            if result:
                st.markdown(f"<div class='result-card'>{result}</div>", unsafe_allow_html=True)
            st.divider()
def tab_dashboard() -> None:
    st.markdown("<div class='premium-card'><div class='card-title'>Dashboard overview</div></div>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Resume loaded", "Yes" if st.session_state.resume_text else "No")
    c2.metric("Job desc loaded", "Yes" if st.session_state.job_text else "No")
    c3.metric("API ready", "Yes" if is_configured() else "No")
    c4.metric(
        "RAG ready",
        "Yes" if st.session_state.kb.is_ready() else "No",
    )
    st.markdown(
        """
        <div class='result-card'>
            <div class='card-title'>Architecture</div>
            <p>User → Streamlit App<br>
            ├─ Resume Parser (PyMuPDF / python-docx)<br>
            ├─ Skill Extractor + Job Matcher → Gemini<br>
            ├─ Recommendations / Roadmap / Interview → Gemini<br>
            └─ PDF Knowledge Base → Embeddings (MiniLM) → FAISS → Gemini RAG</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='result-card'><div class='card-title'>Feature checklist</div></div>", unsafe_allow_html=True)
    features = [
        ("Resume ATS Score", "ATS tab"),
        ("Resume analysis", "Resume tab"),
        ("Job match %", "Job Match tab"),
        ("Skill gap analysis", "Skill Gap tab"),
        ("Course recommendations", "Courses tab"),
        ("Learning roadmap", "Roadmap tab"),
        ("Interview questions", "Interview tab"),
        ("PDF chatbot (RAG)", "Study Q&A tab"),
    ]
    for name, tab in features:
        st.checkbox(name, value=True, disabled=True, label_visibility="visible")
        st.caption(f"→ {tab}")

def main() -> None:
    init_session_state()
    
    if not st.session_state.authenticated:
        auth_flow = st.session_state.get("auth_flow", "login")
        if auth_flow == "signup":
            page_signup()
        else:
            page_login()
        return

    sidebar()
    page = st.session_state.get("page", "home")
    if page == "logout":
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.page = "home"
        st.rerun()
    elif page == "home":
        page_home()
    elif page == "dashboard":
        tab_dashboard()
    elif page == "resume":
        tab_resume()
    elif page == "ats":
        tab_ats()
    elif page == "job_match":
        tab_job_match()
    elif page == "skill_gap":
        tab_skill_gap()
    elif page == "courses":
        tab_courses()
    elif page == "roadmap":
        tab_roadmap()
    elif page == "interview":
        tab_interview()
    elif page == "rag":
        tab_rag()
    elif page == "career":
        tab_career()
    elif page == "full_report":
        tab_full_report()

if __name__ == "__main__":
    main()
