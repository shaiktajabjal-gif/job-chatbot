# 💼 Job Application AI Assistant

An AI-powered chatbot that helps you find and apply for jobs based on your education and skills.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎯 Job Recommendations | Get 5-8 job roles that match your degree, skills, and goals |
| ✉️ Cover Letter Generator | AI writes a personalized cover letter for any job |
| 📄 Resume Tips | Targeted resume advice based on your profile |
| 🎤 Interview Prep | Top interview Q&A for your target role |
| 🗺️ Career Roadmap | Step-by-step path from education to your dream job |
| 🔍 Job Search Strategy | Where and how to apply effectively |

---

## 🚀 Setup & Run

### 1. Add your OpenAI API Key

Open `.env` and replace the placeholder:
```
OPENAI_API_KEY=sk-your-actual-key-here
```
Or simply paste your key in the sidebar when the app opens.

### 2. Run the app

```bash
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## 🗂️ Project Structure

```
Job_chatbot/
├── app.py            ← Main Streamlit application
├── .env              ← Your API key (never share this)
├── requirements.txt  ← Python dependencies
└── README.md         ← This file
```

---

## 💡 How to Use

1. **Fill your profile** in the left sidebar (name, degree, skills, etc.)
2. **Click a Quick Action** button for instant help, or type your own question
3. **Example questions:**
   - *"What jobs suit a B.Tech CSE graduate with Python and ML skills?"*
   - *"Write a cover letter for a Software Engineer role at TCS"*
   - *"How do I prepare for a Data Analyst interview?"*
   - *"Give me a 1-year career roadmap to become a full-stack developer"*

---

## 🔑 Get an OpenAI API Key

1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign up / Log in
3. Navigate to **API Keys** → **Create new secret key**
4. Copy and paste it into `.env` or the sidebar
