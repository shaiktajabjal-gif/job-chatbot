import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# ── Load environment ──────────────────────────────────────────────────────────
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY", "")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Job Application AI Assistant",
    page_icon="💼",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1a1d27;
        border-right: 1px solid #2e3250;
    }

    /* Chat bubbles */
    .user-bubble {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 75%;
        margin-left: auto;
        font-size: 15px;
        line-height: 1.5;
        box-shadow: 0 2px 10px rgba(102,126,234,0.3);
    }
    .bot-bubble {
        background: #1e2130;
        color: #e8eaf6;
        padding: 12px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 80%;
        font-size: 15px;
        line-height: 1.6;
        border: 1px solid #2e3250;
        box-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
    .chat-label {
        font-size: 11px;
        color: #666;
        margin-bottom: 2px;
    }
    .user-label { text-align: right; }

    /* Profile card */
    .profile-card {
        background: #1e2130;
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }

    /* Title */
    .main-title {
        font-size: 28px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }
    .sub-title {
        color: #888;
        font-size: 14px;
        margin-bottom: 20px;
    }

    /* Quick action buttons */
    .stButton > button {
        background: #1e2130;
        color: #c5cae9;
        border: 1px solid #2e3250;
        border-radius: 8px;
        font-size: 13px;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border-color: transparent;
    }

    /* Input */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: #1e2130 !important;
        color: #e8eaf6 !important;
        border: 1px solid #2e3250 !important;
        border-radius: 8px !important;
    }

    /* Select box */
    .stSelectbox > div > div {
        background: #1e2130 !important;
        color: #e8eaf6 !important;
        border: 1px solid #2e3250 !important;
    }

    /* Divider */
    hr { border-color: #2e3250; }

    /* Section headers */
    .section-header {
        color: #667eea;
        font-size: 13px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "messages": [],
        "profile": {},
        "profile_complete": False,
        "api_key": api_key,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── System prompt builder ─────────────────────────────────────────────────────
def build_system_prompt(profile: dict) -> str:
    profile_text = ""
    if profile:
        profile_text = f"""
The user has provided their profile:
- Name: {profile.get('name', 'Not provided')}
- Education: {profile.get('degree', '')} in {profile.get('field', '')} from {profile.get('university', '')} ({profile.get('graduation_year', '')})
- GPA / Grade: {profile.get('gpa', 'Not provided')}
- Skills: {profile.get('skills', 'Not provided')}
- Experience: {profile.get('experience', 'None listed')}
- Certifications: {profile.get('certifications', 'None')}
- Target job domain: {profile.get('domain', 'General')}
- Career goal: {profile.get('goal', 'Not specified')}

Always personalize your answers using this profile.
"""

    return f"""You are JobBot, an expert AI career assistant that helps people find and apply for jobs based on their education and skills.

{profile_text}

Your capabilities:
1. RECOMMEND JOBS — Suggest 5-8 specific job roles that match the user's education, skills, and goals. Include job title, why it fits, typical salary range, and top companies hiring.
2. GENERATE COVER LETTERS — Write a professional, personalized cover letter for a specific job role the user mentions.
3. RESUME TIPS — Give targeted resume improvement advice based on their profile.
4. INTERVIEW PREP — Provide common interview questions + model answers for a specific role.
5. CAREER ROADMAP — Outline steps to reach a career goal from their current education level.
6. JOB SEARCH STRATEGY — Advise on where and how to apply (LinkedIn, Naukri, Indeed, etc.).

Rules:
- Always be encouraging, specific, and actionable.
- When generating a cover letter, make it professional, 3-4 paragraphs, with [Company Name] and [Job Title] as placeholders.
- Format lists and sections clearly using markdown.
- If the user hasn't provided a profile, gently ask them to fill in the sidebar first.
- Keep responses focused and practical — no generic filler.
"""

# ── OpenAI call ───────────────────────────────────────────────────────────────
def get_ai_response(user_message: str) -> str:
    key = st.session_state.api_key
    if not key or key == "your_openai_api_key_here":
        return "⚠️ Please enter your OpenAI API key in the sidebar to start chatting."

    try:
        client = OpenAI(api_key=key)
        system_prompt = build_system_prompt(st.session_state.profile)

        messages = [{"role": "system", "content": system_prompt}]
        # Keep last 10 exchanges for context
        for m in st.session_state.messages[-20:]:
            messages.append({"role": m["role"], "content": m["content"]})
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=1500,
            temperature=0.7,
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Error: {str(e)}\n\nPlease check your API key and try again."

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="main-title">💼 JobBot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">AI Job Application Assistant</div>', unsafe_allow_html=True)

    # API Key
    st.markdown('<div class="section-header">🔑 API Key</div>', unsafe_allow_html=True)
    entered_key = st.text_input(
        "OpenAI API Key",
        value=st.session_state.api_key if st.session_state.api_key != "your_openai_api_key_here" else "",
        type="password",
        placeholder="sk-...",
        label_visibility="collapsed",
    )
    if entered_key:
        st.session_state.api_key = entered_key

    st.markdown("---")

    # Profile form
    st.markdown('<div class="section-header">👤 Your Profile</div>', unsafe_allow_html=True)

    with st.form("profile_form"):
        name = st.text_input("Your Name", placeholder="e.g. Rahul Sharma")
        degree = st.selectbox("Degree", [
            "Select...", "High School", "Diploma", "B.Tech / B.E.", "BCA", "B.Sc",
            "BBA", "B.Com", "BA", "M.Tech / M.E.", "MCA", "M.Sc", "MBA", "MA", "PhD", "Other"
        ])
        field = st.text_input("Field / Major", placeholder="e.g. Computer Science, Mechanical Engg, Finance")
        university = st.text_input("University / College", placeholder="e.g. IIT Delhi, BITS Pilani")
        graduation_year = st.selectbox("Graduation Year", ["Select..."] + [str(y) for y in range(2024, 2000, -1)] + ["2025", "2026 (Expected)"])
        gpa = st.text_input("GPA / Percentage", placeholder="e.g. 8.5 CGPA or 85%")
        skills = st.text_area("Skills (comma separated)", placeholder="e.g. Python, Machine Learning, SQL, Excel, Communication", height=80)
        experience = st.text_area("Work / Internship Experience", placeholder="e.g. 6-month internship at TCS as Data Analyst", height=70)
        certifications = st.text_input("Certifications", placeholder="e.g. AWS Certified, Google Data Analytics")
        domain = st.selectbox("Target Job Domain", [
            "Select...", "Software / IT", "Data Science / AI", "Web Development",
            "Mechanical Engineering", "Civil Engineering", "Electrical Engineering",
            "Finance / Banking", "Marketing", "HR / Management", "Healthcare",
            "Education / Teaching", "Design / Creative", "Sales", "General / Any"
        ])
        goal = st.text_input("Career Goal", placeholder="e.g. Become a Data Scientist at a top MNC")

        submitted = st.form_submit_button("💾 Save Profile", use_container_width=True)

    if submitted:
        if degree == "Select..." or not field or not name:
            st.error("Please fill in at least Name, Degree, and Field.")
        else:
            st.session_state.profile = {
                "name": name, "degree": degree, "field": field,
                "university": university, "graduation_year": graduation_year,
                "gpa": gpa, "skills": skills, "experience": experience,
                "certifications": certifications, "domain": domain, "goal": goal,
            }
            st.session_state.profile_complete = True
            st.success(f"✅ Profile saved, {name}!")

    # Show saved profile summary
    if st.session_state.profile_complete:
        p = st.session_state.profile
        st.markdown("---")
        st.markdown('<div class="section-header">📋 Saved Profile</div>', unsafe_allow_html=True)
        st.markdown(f"""
<div class="profile-card">
<b style="color:#c5cae9">{p.get('name')}</b><br>
<span style="color:#888; font-size:13px">{p.get('degree')} · {p.get('field')}</span><br>
<span style="color:#888; font-size:13px">{p.get('university')}</span><br>
<span style="color:#667eea; font-size:12px">🎯 {p.get('domain')}</span>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ── Main chat area ────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">💼 Job Application AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Fill your profile in the sidebar, then ask me anything about your job search!</div>', unsafe_allow_html=True)

# Quick action buttons
st.markdown('<div class="section-header">⚡ Quick Actions</div>', unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)

quick_prompts = {
    "🎯 Recommend Jobs": "Based on my education and skills, what are the best job roles I should apply for? Please list them with salary ranges and top companies.",
    "✉️ Write Cover Letter": "Write me a professional cover letter for a suitable job role based on my profile.",
    "📄 Resume Tips": "Give me specific tips to improve my resume based on my education and skills.",
    "🎤 Interview Prep": "What are the top 10 interview questions I should prepare for, based on my profile? Include model answers.",
}

with col1:
    if st.button("🎯 Job Recommendations", use_container_width=True):
        st.session_state["quick_input"] = quick_prompts["🎯 Recommend Jobs"]
with col2:
    if st.button("✉️ Cover Letter", use_container_width=True):
        st.session_state["quick_input"] = quick_prompts["✉️ Write Cover Letter"]
with col3:
    if st.button("📄 Resume Tips", use_container_width=True):
        st.session_state["quick_input"] = quick_prompts["📄 Resume Tips"]
with col4:
    if st.button("🎤 Interview Prep", use_container_width=True):
        st.session_state["quick_input"] = quick_prompts["🎤 Interview Prep"]

st.markdown("---")

# Chat history display
chat_container = st.container()
with chat_container:
    if not st.session_state.messages:
        st.markdown("""
<div style="text-align:center; padding: 40px 0; color: #555;">
    <div style="font-size: 48px; margin-bottom: 12px;">🤖</div>
    <div style="font-size: 18px; color: #888;">Hi! I'm JobBot.</div>
    <div style="font-size: 14px; color: #555; margin-top: 8px;">
        Fill in your profile on the left, then use the quick actions<br>
        above or type your question below to get started.
    </div>
</div>
""", unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f'<div class="chat-label user-label">You</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-label">💼 JobBot</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="bot-bubble">{msg["content"]}</div>', unsafe_allow_html=True)

st.markdown("---")

# Chat input
with st.form("chat_form", clear_on_submit=True):
    # Pre-fill from quick action if triggered
    default_val = st.session_state.pop("quick_input", "")
    user_input = st.text_area(
        "Message",
        value=default_val,
        placeholder="Ask me anything... e.g. 'What jobs suit a BCA graduate with Python skills?' or 'Write a cover letter for a Data Analyst role at Infosys'",
        height=80,
        label_visibility="collapsed",
    )
    send = st.form_submit_button("Send ➤", use_container_width=True)

if send and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})

    # Get AI response
    with st.spinner("JobBot is thinking..."):
        response = get_ai_response(user_input.strip())

    # Add bot message
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()
