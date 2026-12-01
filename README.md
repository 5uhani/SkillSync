# SkillSync 🚀
### Enterprise Skill Intelligence, Automated Assessment & Workforce Capability Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![React](https://img.shields.io/badge/React-18.0%2B-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-FF6F61?style=for-the-badge&logo=databricks&logoColor=white)](https://trychroma.com)

---

## 📖 Overview

**SkillSync** is an AI-powered enterprise platform designed to bridge the gap between organizational talent capabilities and mission-critical project demands. It delivers real-time competency analytics, certified technical self-assessments, automated mentor pairing, and an intelligent Retrieval-Augmented Generation (RAG) assistant for career roadmapping.

---

## ✨ Key Platform Highlights

```
                ┌─────────────────────────────────────────────────────────────┐
                │                     SKILLSYNC ECOSYSTEM                     │
                └──────────────────────────────┬──────────────────────────────┘
                                               │
         ┌───────────────────┬─────────────────┴─────────────────┬───────────────────┐
         ▼                   ▼                                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐                 ┌─────────────────┐ ┌─────────────────┐
│ Competency Hub  │ │ Assessment Quiz │                 │ "Match Me" SME  │ │ RAG AI Advisor  │
│ - Radar Chart   │ │ - L1 to L5 Bank │                 │ - 4-Factor Match│ │ - Vector Search │
│ - Bar Benchmark │ │ - Timed 90s     │                 │ - 1-on-1 Buddy  │ │ - Live DB RAG   │
│ - Gap Analytics │ │ - Leaderboards  │                 │ - Session Claim │ │ - Hybrid Fallback│
└─────────────────┘ └─────────────────┘                 └─────────────────┘ └─────────────────┘
```

1. **Interactive Competency Benchmarking**: Zero-dependency, hand-drawn SVG Radar and Grouped-Bar charts comparing individual proficiencies against target project benchmarks and live market demand.
2. **Certified Skill Assessment & Quizzes**: Multi-tier question banks (Levels 1 to 5) across Java, Python, Kubernetes, Cloud Security, React, SQL, Docker, ML, and AWS. Features timed evaluations, instant scoring, question-by-question technical explanations, and gamified multi-period leaderboards (Daily, Weekly, Monthly, All-Time).
3. **"Match Me" Faculty Pairing Algorithm**: 4-factor heuristic affinity matching (Skill proficiency, Office location, Department, Bandwidth) connecting learners with internal Subject Matter Experts (SMEs).
4. **Enterprise RAG & AI Assistant**: Semantic search over organizational skill repositories, project requirements, and learning resources using ChromaDB, Sentence-Transformers (`all-MiniLM-L6-v2`), and Groq LLMs with an offline deterministic fallback engine.
5. **External Learning Hub**: Real-time course search and aggregation across YouTube, Coursera, and Udemy.
6. **Manager & Admin Operations**: Real-time project skill gap heatmaps, department inventory analytics, role mapping, and automated AI resume parsing.

---

## 📸 Platform Screenshots

<details>
<summary><b>Learner (Employee) Dashboard</b></summary>
<br>
<img src="frontend/assets/EMP1.png" alt="Employee Dashboard" width="100%"/>
<br>
<img src="frontend/assets/EMP_2.png" alt="Employee Skills" width="100%"/>
<br>
<img src="frontend/assets/EMP_3.png" alt="Employee Match" width="100%"/>
<br>
<img src="frontend/assets/EMP_Feature_1.png" alt="Feature 1" width="100%"/>
<br>
<img src="frontend/assets/EMP_Feature_2.png" alt="Feature 2" width="100%"/>
</details>

<details>
<summary><b>SME (Faculty) Portal</b></summary>
<br>
<img src="frontend/assets/SME1.png" alt="SME Dashboard" width="100%"/>
<br>
<img src="frontend/assets/SME2.png" alt="SME Sessions" width="100%"/>
<br>
<img src="frontend/assets/SME3.png" alt="SME Profile" width="100%"/>
</details>

<details>
<summary><b>Manager Analytics</b></summary>
<br>
<img src="frontend/assets/MGR1.png" alt="Manager Dashboard" width="100%"/>
<br>
<img src="frontend/assets/MGR2.png" alt="Team Analytics" width="100%"/>
</details>

<details>
<summary><b>Admin Console</b></summary>
<br>
<img src="frontend/assets/ADM.png" alt="Admin Dashboard" width="100%"/>
<br>
<img src="frontend/assets/ADM_Feature.png" alt="Bulk Actions" width="100%"/>
<br>
<img src="frontend/assets/ADM_Feature_2.png" alt="Feature Config" width="100%"/>
</details>

---

## 🏛️ System Architecture

```
+-----------------------------------------------------------------------------------------+
|                              FRONTEND (React 18 + Vite + TailwindCSS)                   |
|  - Employee Dashboard  |  - SME Faculty Hub  |  - Manager Heatmap  |  - Admin Console   |
+--------------------------------------------+--------------------------------------------+
                                             | REST API / JWT
                                             v
+-----------------------------------------------------------------------------------------+
|                              BACKEND (Flask 3 + SQLAlchemy ORM)                         |
|  - JWT Role Auth Middleware (@role_required)  |  - Flasgger OpenAPI Docs (/apidocs/)    |
|  - Pydantic Schema Validation                 |  - Quiz & Leaderboard Evaluation        |
+---------------------+--------------------------------------+----------------------------+
                      |                                      |
                      v                                      v
+------------------------------------------+ +--------------------------------------------+
|             RELATIONAL DB                | |             AI & VECTOR PIPELINE           |
|  - Users, Roles & UserSkills             | |  - ChromaDB Vector Store (`vector_db/`)    |
|  - Projects & Skill Requirements         | |  - SentenceTransformers (all-MiniLM-L6-v2) |
|  - QuestionBank & QuizSessions           | |  - Groq LLM (openai/gpt-oss-120b, Llama-3) |
|  - BuddyRequests & TrainingSessions      | |  - Rule-Based Grounded Fallback Engine     |
+------------------------------------------+ +--------------------------------------------+
```

---

## 👥 Role Matrix & Permissions

| Feature / Capability | Learner (EMPLOYEE) | Faculty (SME) | Manager (MANAGER) | Admin (ADMIN) |
| :--- | :---: | :---: | :---: | :---: |
| **Competency Radar & Bar Charts** | ✅ | ✅ | ✅ | ✅ |
| **Launch Self-Assessment Quizzes** | ✅ | ✅ | ✅ | ✅ |
| **View Leaderboards & Badges** | ✅ | ✅ | ✅ | ✅ |
| **"Match Me" Mentor Pairing** | ✅ | ✅ | ✅ | ✅ |
| **AI Knowledge Assistant Chatbot** | ✅ | ✅ | ✅ | ✅ |
| **External Course Search** | ✅ | ✅ | ✅ | ✅ |
| **Claim Requests & Host Sessions** | ❌ | ✅ | ❌ | ✅ |
| **Manage Mentoring Capacity & Bio**| ❌ | ✅ | ❌ | ✅ |
| **Department Skill Heatmaps** | ❌ | ❌ | ✅ | ✅ |
| **Project Skill Gap Analytics** | ❌ | ❌ | ✅ | ✅ |
| **Employee & Role CRUD Management**| ❌ | ❌ | ❌ | ✅ |
| **AI Resume Parser & Bulk Onboard**| ❌ | ❌ | ❌ | ✅ |

---

## 🛠️ Tech Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend** | React 18, Vite 5, TailwindCSS 3, Lucide / Custom SVGs |
| **Backend** | Python 3.10+, Flask 3.0, Flask-SQLAlchemy, Flask-JWT-Extended, Flasgger |
| **Database** | SQLite (Dev) / PostgreSQL (Prod), SQLAlchemy 2.0 |
| **AI & Vector DB** | ChromaDB, Sentence-Transformers (`all-MiniLM-L6-v2`), Groq LLM API |
| **Validation & Auth** | Pydantic 2.0+, PyJWT, bcrypt |
| **Testing** | Pytest 8.4, AnyIO |

---

## 🗄️ Database Setup & Configuration

SkillSync uses **SQLAlchemy 2.0 ORM** and supports multiple relational database backends, from zero-configuration local SQLite to production PostgreSQL and MySQL.

### Entity-Relationship Diagram (ERD)
![SkillSync ERD](frontend/assets/ERD.jpeg)

### 1. Configure Database Connection (`backend/.env`)

Create or update your `backend/.env` file:

```bash
# ==========================================
# Database Connection Options
# ==========================================

# Option A: SQLite (Recommended for Instant / Local Development - No Server Needed)
DATABASE_URL=sqlite:///skillsync.db

# Option B: PostgreSQL (Recommended for Team Staging & Production)
# DATABASE_URL=postgresql+psycopg://skillsync_user:YourStrongPassword@localhost:5432/Skill_Sync

# Option C: MySQL / MariaDB
# DATABASE_URL=mysql+pymysql://skillsync_user:YourStrongPassword@localhost:3306/skill_sync

# ==========================================
# Security & AI Keys
# ==========================================
SECRET_KEY=skillsync_production_secret_key_2026
JWT_SECRET_KEY=skillsync_jwt_super_secret_key_2026
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

---

### 2. Database Server Setup (If using PostgreSQL / MySQL)

#### PostgreSQL Setup:
```sql
-- Connect to PostgreSQL as superuser
CREATE USER skillsync_user WITH PASSWORD 'SkillSync2026Password';
CREATE DATABASE "Skill_Sync" OWNER skillsync_user;
GRANT ALL PRIVILEGES ON DATABASE "Skill_Sync" TO skillsync_user;
```

#### MySQL Setup:
```sql
-- Connect to MySQL as root
CREATE DATABASE skill_sync CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'skillsync_user'@'localhost' IDENTIFIED BY 'SkillSync2026Password';
GRANT ALL PRIVILEGES ON skill_sync.* TO 'skillsync_user'@'localhost';
FLUSH PRIVILEGES;
```

---

### 3. Verify Database Connectivity

Before running the server, test that Flask can communicate with the configured database:

```bash
cd backend
python test_connection.py
```

*Expected output:*
```
PC1 -> PC2 PostgreSQL connection: OK
Result: 1
```

---

### 4. Create Tables & Seed Initial Data

Run the database seed script to auto-generate all relational tables (Users, Roles, Departments, Locations, Skills, Question Banks, Course Catalogs, Projects, and Sessions):

```bash
cd backend
python init_db.py
```

---

### 5. Vector Database (ChromaDB) Setup

The AI Knowledge Assistant and RAG chatbot use **ChromaDB** with sentence embeddings stored locally in `backend/vector_db/`:

```bash
cd backend
python test_rag.py
```
*This command verifies semantic embedding generation and local vector retrieval.*

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**
- **Git**

---

### 2. Backend Setup

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create and activate a Python virtual environment
python -m venv venv
.\venv\Scripts\activate      # On Windows
# source venv/bin/activate   # On macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Verify DB connection and seed initial data
python init_db.py          # creates tables + demo accounts
python test_connection.py

# 5. Run the automated test suite
python -m pytest

# 6. Start the Flask backend server (Runs on http://localhost:5000)
python run.py
```

> **Note**: Interactive Swagger/OpenAPI documentation is available at `http://localhost:5000/apidocs/`

---

> **Deploying the frontend (Netlify/Vercel)?** The backend must be hosted separately. Set `VITE_API_BASE_URL` to its URL at build time (see `frontend/.env.example`); `frontend/public/_redirects` already handles React Router deep links.

### 3. Frontend Setup

```bash
# 1. Open a new terminal and navigate to frontend directory
cd frontend

# 2. Install npm dependencies
npm install

# 3. Start the Vite development server (Runs on http://localhost:5173)
npm run dev
```

---

## 🔑 Default Credentials & Role Accounts

| Role | Employee Code | Password | Default View |
| :--- | :--- | :--- | :--- |
| **Employee** | `EMP001` | `Password@123` | Learner Dashboard, Radar Charts, Quizzes |
| **SME Faculty** | `SME001` | `Password@123` | SME Mentorship Console, Session Claiming |
| **Manager** | `MGR001` | `Password@123` | Project Skill Gap Heatmaps, Team Inventory |
| **Admin** | `ADMIN001` | `Password@123` | Employee CRUD, Catalog Management (use the "Admin Portal" toggle on the login page) |

> These accounts are created by `python init_db.py` (run it once after installing the backend dependencies).

---

## 🧪 Testing & Verification

The test suite covers unit and integration tests for authentication, role middleware, quiz evaluations, leaderboards, faculty capacity, external course search, and RAG retrieval.

```bash
cd backend
python -m pytest
```

```
============================= test session starts =============================
collected 31 items

tests\test_admin.py .......                                              [ 22%]
tests\test_auth.py ........                                              [ 48%]
tests\test_employee.py ....                                              [ 61%]
tests\test_health.py ..                                                  [ 67%]
tests\test_new_features.py .....                                         [ 83%]
tests\test_rag.py ...                                                    [ 93%]
tests\test_sme.py ..                                                     [100%]

============================= 31 passed in 100% =============================
```

---

## 📁 Repository Directory Structure

```
SkillSync/
├── DOCUMENTATION.md             # Exhaustive architecture and system analysis document
├── README.md                    # Project overview and quickstart guide
├── backend/
│   ├── app/
│   │   ├── models.py            # SQLAlchemy database models
│   │   ├── middleware.py        # JWT authentication & role decorators
│   │   ├── rag/                 # ChromaDB retriever, embeddings & Groq LLM
│   │   ├── routes/              # Flask Blueprints (auth, employee, quiz, sme, admin, etc.)
│   │   ├── schemas/             # Pydantic validation schemas
│   │   └── services/            # Business logic (quiz_service, buddy_service, matching, etc.)
│   ├── rag_data/                # Domain documents for vector retrieval
│   ├── tests/                   # Automated pytest test suites (31 tests)
│   ├── config.py                # Environment configuration
│   ├── create_employee.py       # Seed script for initial database state
│   ├── requirements.txt         # Backend Python dependencies
│   └── run.py                   # Flask server entry point
└── frontend/
    ├── src/
    │   ├── components/          # Reusable UI (SelfAssessmentModal, TopBar, Charts, Podium, etc.)
    │   ├── context/             # AuthContext for session management
    │   ├── pages/               # Dashboards (Employee, SME, Manager, Admin, Login)
    │   ├── services/            # Centralized API client (api.js)
    │   ├── index.css            # Custom design tokens & animations
    │   └── App.jsx              # Routing & protected route configuration
    ├── package.json             # Frontend JavaScript dependencies
    └── vite.config.js           # Vite build configuration
```

---

## 📚 Deep-Dive Technical Documentation

For an in-depth analysis of the database schema, entity-relationship models, AI/RAG prompt engineering, and complete REST API parameter definitions, refer to [DOCUMENTATION.md](file:///d:/Projects/SkillSync/DOCUMENTATION.md).

---

## 📄 License

This project is licensed under the MIT License — see the LICENSE file for details.
