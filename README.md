# 🚀 AI Career Mentor — Intelligence Suite

> **Production-Ready, Enterprise AI Career Mentorship Platform** powered by **8 Machine Learning Models** trained on **1.6+ Million Industry Career Records** across 63 Specialized Professions. Features a high-performance **Material 3 + Glassmorphism Web Application** with a **FastAPI REST API Backend**.

---

## 📁 Clean Architecture & Folder Structure

```
d:/AI_Career_Mentor_AI_LAB/
│
├── backend/                         # 🌐 FastAPI REST API Backend (Deploy to Render)
│   ├── server.py                    # FastAPI REST API Server (Port 8000 / $PORT)
│   ├── mentor_engine.py             # Core Python Inference Engine for all 8 ML Models
│   ├── country_data.py              # Global Economic Matrix, Currencies & Numbeo 2026 PPP Indices
│   ├── career_utils.py              # Encoding & Text Utility Helpers
│   ├── category_mappings.json       # Canonical dropdown lists & role mappings
│   ├── requirements.txt             # Python Dependencies (FastAPI, Scikit-Learn, Pandas)
│   ├── Procfile                     # Render Start Command
│   ├── AI_Career_Mentor_models/     # 8 Trained Machine Learning Model Bundles (.pkl) & Metrics
│   └── catalogs/                    # Curated Catalogs & Knowledge Bases
│
├── frontend/                        # 🎨 Material 3 + Glassmorphism Static Frontend (Deploy to Vercel)
│   ├── index.html                   # Single-page Web Application
│   ├── config.js                    # Backend URL configuration (Render URL)
│   ├── vercel.json                  # Vercel Frontend Deployment Configuration
│   ├── css/m3-glass.css             # Custom Glassmorphism, Dark Mode, Animations & Mobile Drawer
│   └── js/app.js                    # REST Client, GitHub Live Auto-Fetch, Dynamic API Connector
│
├── AI_Career_Mentor_datasets/       # 📊 8 Raw Industry Datasets (200,000 Rows Each)
├── training_scripts/                # ⚙️ Data Processing & Model Training Pipelines
├── render.yaml                      # 🚀 Render Blueprint Configuration
└── run_webapp.bat                   # 🚀 1-Click Local Launcher (Backend :8000 + Frontend :3000)
```

---

## ⚡ 8 AI Intelligence Modules Overview

1. **📄 Resume ATS & Keyword Scanner (`01_resume`)**:
   - Analyzes resume word count, keywords, certifications, and skills to predict ATS Pass Score & Category rating.
2. **🎯 Skill Gap & Career Readiness Analyzer (`02_skillgap`)**:
   - Automatically benchmarks user's current skills against target role standards, computes readiness score, missing skills count, transition time, and recommends specific courses.
3. **🗺️ Career Roadmap Duration & Curriculum Studio (`03_roadmap`)**:
   - Generates full 5-Phase Basic-to-Advanced learning paths (Phase 1 Fundamentals ➔ Phase 5 Capstone & Certifications) with weekly hours, milestones, and project blueprints.
4. **💡 AI Interview Question Generator & Prep Studio (`04_interview`)**:
   - Role-specific curated question bank (Top 25 High-Impact questions by default, expandable to 300+), categorized into Technical, Behavioral, and Situational questions with STAR answer frameworks.
5. **💼 LinkedIn Profile Reviewer (`05_linkedin`)**:
   - Evaluates profile completeness, connections network, summary word count, and engagement consistency.
6. **🐙 GitHub Portfolio Reviewer & Live Auto-Fetch (`06_github`)**:
   - Automatically fetches live public repositories, stars, commit streak, and languages via GitHub REST API with 1-click URL input.
7. **💵 Real Global Salary Predictor (`07_salary`)**:
   - Multi-currency compensation estimation with Numbeo 2026 Cost of Living, Purchasing Power Parity (PPP), and monthly breakdown across 10+ countries.
8. **🚀 AI Career Path Recommender (`08_career`)**:
   - Interactive 1-click passion pills & skill matching to recommend Top 3 & Top 5 career specializations with custom AI reasoning.

---

## 🌐 Production Cloud Deployment Guide

### 1. Deploy Backend to Render (100% Free):
1. Go to **[Render.com](https://render.com/)** and sign in with GitHub.
2. Click **New +** ➔ **Web Service** ➔ select your repository.
3. Set:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn server:app --host 0.0.0.0 --port $PORT`
   - *(Optional)* **Environment Variable:** `ALLOWED_ORIGINS` = your Vercel URL (e.g. `https://your-app.vercel.app`) or `*`.
4. Click **Deploy Web Service** ➔ Note your backend URL (e.g. `https://ai-career-mentor-backend-gfoc.onrender.com`).

### 2. Deploy Frontend to Vercel (100% Free):
1. Update `BACKEND_URL` in `frontend/config.js` if your Render URL is different.
2. Go to **[Vercel.com](https://vercel.com/)** and import your repository.
3. Set:
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Other`
4. Click **Deploy** — Vercel will serve the static frontend globally!

---

## 🚀 How to Run Locally

Double-click [`run_webapp.bat`](file:///d:/AI_Career_Mentor_AI_LAB/run_webapp.bat), or run in two terminals:
```bash
# Terminal 1 (Backend on port 8000)
cd backend
..\.venv\Scripts\uvicorn.exe server:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 (Frontend on port 3000)
cd frontend
..\.venv\Scripts\python.exe -m http.server 3000
```
Open **`http://localhost:3000`** in your browser.
