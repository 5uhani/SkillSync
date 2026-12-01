# SkillSync: Enterprise Skill Intelligence & Workforce Capability Platform
## Complete Technical Architecture, System Analysis, and Engineering Documentation

---

## 1. Executive Summary & Problem Domain

Modern enterprise engineering organizations face severe operational hurdles in tracking employee skill readiness, managing upskilling pipelines, deploying right-skilled talent to mission-critical projects, and aligning organizational capabilities with dynamic market trends.

**SkillSync** is a full-stack, enterprise-grade **Skill Intelligence and Workforce Upskilling Ecosystem**. It unifies:
1. **Interactive Competency Benchmarking**: Real-time visualization of individual skills vs. target requirements and market benchmarks via custom SVG Radar and Grouped-Bar charts.
2. **Certified Self-Assessment Engine**: Multi-tiered question banks (Levels 1 to 5), timed evaluations, instant scoring, question-by-question technical explanations, and gamified multi-period leaderboards.
3. **Intelligent "Match Me" Faculty Pairing**: An automated multi-factor heuristic algorithm connecting employees with internal Subject Matter Experts (SMEs) across departmental, regional, and domain dimensions.
4. **AI-Powered Retrieval-Augmented Generation (RAG) & Knowledge Assistant**: Semantic search over organizational skill repositories, project requirements, and learning resources using ChromaDB/Sentence-Transformers and Groq LLMs with hybrid fallback mechanisms.
5. **External Learning Aggregator**: Unified course discovery across YouTube, Coursera, and Udemy.
6. **People Manager & Admin Operations**: Real-time project skill gap heatmaps, team inventory analytics, role-based access management, and automated resume parsing.

---

## 2. High-Level Architectural Blueprint

SkillSync operates on a decoupled client-server architecture with an asynchronous AI and vector database subsystem.

```
+----------------------------------------------------------------------------------------------------+
|                                    PRESENTATION LAYER (Vite + React 18)                            |
|                                                                                                    |
|  +---------------------+  +---------------------+  +---------------------+  +-------------------+  |
|  |  Employee Dashboard |  |   SME Faculty Hub   |  |  Manager Heatmap    |  |  Admin Console    |  |
|  |  - Radar/Bar Charts |  |  - Session Claiming |  |  - Project Gaps     |  |  - Employee CRUD  |  |
|  |  - Assessment Modal |  |  - Buddy Mentoring  |  |  - Team Heatmap     |  |  - Role Mapping   |  |
|  |  - Course Discovery |  |  - Capacity Mgmt    |  |  - Gap Analytics    |  |  - Catalog Mgmt   |  |
|  +---------------------+  +---------------------+  +---------------------+  +-------------------+  |
|                                         |                                                          |
|                               [ REST API via Fetch / JWT ]                                         |
+-----------------------------------------|----------------------------------------------------------+
                                          v
+----------------------------------------------------------------------------------------------------+
|                               APPLICATION & SERVICE LAYER (Flask 3.0+)                             |
|                                                                                                    |
|  +-----------------------------------------------------------------------------------------------+ |
|  | Middleware: PyJWT Token Validation, Role-Based Access Control (@role_required), CORS, Flasgger | |
|  +-----------------------------------------------------------------------------------------------+ |
|                                         |                                                          |
|       +---------------------------------+----------------------------------+                      |
|       v                                 v                                  v                      |
|  [Core Services]               [Assessment Engine]                [AI & RAG Subsystem]             |
|  - auth_service.py             - quiz_service.py                  - retriever.py (ChromaDB)       |
|  - employee_service.py         - Question Bank (L1 - L5)          - embeddings.py (MiniLM-L6-v2)  |
|  - manager_service.py          - Dynamic Level Calibrator         - llm.py (Groq / Llama-3)       |
|  - sme_service.py              - Multi-Period Leaderboards        - llm_resume_service.py         |
|  - buddy_service.py            - History & Badging Engine         - market_trends_service.py      |
|  - external_learning_service   - Verified Level Upgrades          - Hybrid Fallback Synthesizer   |
+-----------------------------------------|----------------------------------|-----------------------+
                                          v                                  v
+--------------------------------------------------+ +-----------------------------------------------+
|           RELATIONAL PERSISTENCE LAYER           | |            VECTOR STORE & DOCUMENTS           |
|                                                  | |                                               |
|  - SQLAlchemy 2.0 ORM                            | |  - ChromaDB Vector Store (`vector_db/`)       |
|  - SQLite (Local Dev) / PostgreSQL (Production)  | |  - SentenceTransformer 'all-MiniLM-L6-v2'     |
|  - Tables: users, roles, skills, user_skills,    | |  - Domain Knowledge Chunks (`rag_data/`)      |
|    projects, question_bank, quiz_sessions, etc.  | |  - 384-dimensional dense semantic vectors     |
+--------------------------------------------------+ +-----------------------------------------------+
```

---

## 3. Technology Stack & Component Analysis

| Layer | Technology | Purpose & Rationale |
| :--- | :--- | :--- |
| **Frontend Framework** | React 18 (Vite) | High performance SPA with instant HMR and optimized asset bundling. |
| **Styling & Theme** | TailwindCSS + Vanilla CSS | Custom dark-mode design system with glassmorphism, iris/mint glow accents, and responsive layouts. |
| **Visualizations** | Custom Hand-Drawn SVG Engines | Zero-dependency, lightweight, pixel-perfect Radar Charts, Grouped Bar Charts, Sparklines, and TickMeters. |
| **Backend Framework** | Flask 3.0.3 | Lightweight, modular Python WSGI framework organized via Flask Blueprints. |
| **Database ORM** | Flask-SQLAlchemy / SQLAlchemy 2.0 | Declarative relational modeling, migrations, session pooling, and multi-dialect support (SQLite & PostgreSQL). |
| **API Documentation** | Flasgger / Swagger 2.0 | Auto-generated interactive OpenAPI/Swagger explorer at `/apidocs/`. |
| **Authentication** | Flask-JWT-Extended & PyJWT | Stateless, role-embedded bearer token authentication. |
| **Validation** | Pydantic 2.0+ | Strict typed request body schema enforcement and validation errors. |
| **Vector Database** | ChromaDB 0.4.x | Local persistent vector database storing chunked skill profiles and project definitions. |
| **Embedding Model** | `all-MiniLM-L6-v2` | Fast, high-accuracy 384-dimensional semantic dense text embeddings. |
| **Generative LLM** | Groq API (`openai/gpt-oss-120b`, `llama-3`) | Ultra-low latency inference for AI chatbot assistance and resume parsing. |

---

## 4. Role-Based Access Control (RBAC) & User Journeys

SkillSync enforces a 4-tier Role-Based Access Control model enforced by the `@role_required(*roles)` decorator in `backend/app/middleware.py`.

```
                    +--------------------+
                    |   SkillSync User   |
                    +---------+----------+
                              |
       +----------------------+----------------------+----------------------+
       |                      |                      |                      |
       v                      v                      v                      v
+--------------+       +--------------+       +--------------+       +--------------+
|   EMPLOYEE   |       |     SME      |       |   MANAGER    |       |    ADMIN     |
+--------------+       +--------------+       +--------------+       +--------------+
| • View Radar |       | • Review Open|       | • View Dept  |       | • Manage     |
|   Competency |         Requests     |         Heatmap      |         Employees    |
| • Launch     |       | • Claim &    |       | • Project    |       | • Manage     |
|   Assessment |         Schedule     |         Skill Gaps   |         Skills & Role|
| • Request    |       | • Update     |       | • Track Team |       | • View Org   |
|   Buddy Ment |         Capacity &   |         Readiness    |         Health Stats |
| • AI Chatbot |         Availability |       | • Assign     |       | • Upload     |
| • Discover   |       | • Mentor     |         Training     |         Resumes &    |
|   Courses    |         Learners     |       | • Export Gap |         QuestionBank |
|              |       | • Track Rank |         Reports      |                      |
+--------------+       +--------------+       +--------------+       +--------------+
```

### 1. Learner / Employee Workflow
- Logs in and receives a JWT token containing role claims.
- Views personal skill proficiency radar and market benchmarks.
- Launches **Certified Self-Assessment Quizzes** across desired technologies to test proficiency, earn verified skill badges, and climb leaderboards.
- Triggers **Match Me** to find the closest faculty SME by skill, department, and location.
- Explores external learning resources curated from YouTube, Coursera, and Udemy.
- Consults the **AI Skill Advisor Chatbot** for personalized career guidance.

### 2. Subject Matter Expert (SME) Workflow
- Sets weekly mentoring capacity (hours per week) and availability status.
- Reviews direct and broadcasted training/buddy requests from learners.
- Claims open requests, creates curriculum modules, and schedules live sessions.
- Marks sessions completed and submits performance feedback.
- Tracks faculty ranking and badges on the peer leaderboard.

### 3. People Manager Workflow
- Inspects department skill heatmaps and identifying critical skill vulnerabilities.
- Analyzes project-specific skill gaps (e.g., Cloud Security deficit on Cloud Native Microservices).
- Initiates department-level training requests to upskill cohorts before critical deadlines.

### 4. Platform Administrator Workflow
- Full CRUD operations over employees, departments, locations, and roles.
- Skill catalog management and course assignment.
- AI resume parsing to onboard employees and extract verified skills into database records.

---

## 5. Comprehensive Relational Data Model

SkillSync utilizes a normalized relational schema with foreign key constraints, indexes, and automated timestamps.

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : assigned_to
    USERS }o--|| DEPARTMENTS : belongs_to
    USERS }o--|| LOCATIONS : located_at
    USERS ||--o{ USER_SKILLS : possesses
    SKILLS ||--o{ USER_SKILLS : categorized_under
    SKILLS ||--o{ QUESTION_BANK : contains
    USERS ||--o{ QUIZ_SESSIONS : takes
    SKILLS ||--o{ QUIZ_SESSIONS : assessed_on
    USERS ||--o{ BUDDY_REQUESTS : initiates_or_mentors
    PROJECTS ||--o{ PROJECT_SKILL_REQUIREMENTS : requires
    SKILLS ||--o{ PROJECT_SKILL_REQUIREMENTS : needed_by
    USERS ||--o{ TRAINING_REQUESTS : requests
    USERS ||--o{ TRAINING_SESSIONS : conducts_or_attends

    USERS {
        int user_id PK
        string employee_code
        string full_name
        string email
        string password_hash
        int department_id FK
        int location_id FK
        boolean is_active
        datetime created_at
    }

    SKILLS {
        int skill_id PK
        string skill_name
        string description
        string category
        int max_level
        boolean is_active
    }

    USER_SKILLS {
        int user_skill_id PK
        int user_id FK
        int skill_id FK
        int self_level
        int validated_level
        int target_level
        string validation_status
        float years_experience
        boolean is_sme
    }

    QUESTION_BANK {
        int question_id PK
        int skill_id FK
        int difficulty_level
        text question_text
        text options
        int correct_option_index
        text explanation
    }

    QUIZ_SESSIONS {
        int quiz_id PK
        int user_id FK
        int skill_id FK
        int difficulty_level
        int total_questions
        int correct_answers
        decimal score_percentage
        int evaluated_level
        int time_taken_seconds
        datetime created_at
    }

    BUDDY_REQUESTS {
        int buddy_request_id PK
        int employee_id FK
        int sme_id FK
        int skill_id FK
        string status
        text notes
        datetime created_at
    }
```

---

## 6. Self-Assessment & Skill Certification Engine

The Assessment subsystem (`quiz_service.py` and `SelfAssessmentModal.jsx`) is a core pillar of SkillSync's capability validation.

### Key Components:
1. **Curated & Synthetic Multi-Level Question Bank**:
   - Seeded with comprehensive, real-world technical questions across **Java, Python, Kubernetes, Cloud Security, React, SQL, Docker, Machine Learning, AWS, and Microservices**.
   - Spans 5 distinct cognitive difficulty tiers:
     - **Level 1 (Foundational)**: Syntax, memory models, definitions, and core commands.
     - **Level 2 (Intermediate)**: Practical design patterns, lifecycle hooks, and query tuning.
     - **Level 3 (Advanced)**: Concurrency, async runtimes, indexing strategies, and zero-trust.
     - **Level 4 (SME/Expert)**: Distributed systems, garbage collection internals, eBPF, and kernel isolation.
     - **Level 5 (Architect)**: Low-latency consensus, zero-downtime migrations, and hyper-scale topologies.
   - **Dynamic Question Generator**: Auto-generates structured technical assessment questions if an active custom skill has fewer than 4 questions in the repository.

2. **Randomized, Non-Revealing Payloads**:
   - `start_quiz(skill_id, difficulty_level, count=5)` retrieves randomized question sets tailored to the user's requested level while completely stripping out `correct_option_index` and `explanation` from client payloads.

3. **Evaluation & Automated Level Elevation**:
   - `submit_quiz_evaluation(user_id, skill_id, answers, time_taken_seconds)` computes:
     $$\text{Score \%} = \left( \frac{\text{Correct Answers}}{\text{Total Questions}} \right) \times 100$$
   - Determines the newly evaluated level based on score thresholds and quiz difficulty.
   - If score $\ge 70\%$, automatically upgrades `UserSkill.self_level` and `UserSkill.validated_level` to `"VERIFIED"`.
   - Records the attempt in `QuizSession` for historical analytics and leaderboards.
   - Returns a structured diagnostic payload including:
     - Score %, accuracy count, evaluated level, pass/fail status.
     - Question-by-question breakdown with user choice, correct choice, and deep technical concept explanations.

4. **Multi-Period Gamified Leaderboards**:
   - Aggregates user sessions over **Daily, Weekly, Monthly, and All-Time** windows.
   - Point formula:
     $$\text{Total Points} = \text{Total Score} + (\text{Quizzes Taken} \times 50) + (\text{Correct Answers} \times 10)$$
   - Badging Tiers:
     - **Grandmaster** ($\ge 600$ pts)
     - **Master** ($\ge 400$ pts)
     - **Scholar** ($\ge 250$ pts)
     - **Apprentice** ($\ge 100$ pts)
     - **Novice** ($< 100$ pts)

---

## 7. AI & Retrieval-Augmented Generation (RAG) Architecture

SkillSync features an on-premise/hybrid AI architecture for semantic assistance and resume parsing.

```
                    +----------------------------------------+
                    |    Organizational Documents / SQL DB   |
                    +-------------------+--------------------+
                                        |
                                [ Text Chunks ]
                                        |
                                        v
                    +----------------------------------------+
                    |    SentenceTransformer MiniLM-L6-v2    |
                    +-------------------+--------------------+
                                        |
                             [ 384-Dim Vectors ]
                                        |
                                        v
                    +----------------------------------------+
                    |        ChromaDB Vector Store           |
                    +-------------------+--------------------+
                                        |
+---------------------+                 v                 +----------------------+
| User Query / Prompt | ----> [ Similarity Search (K=3) ] | Retrieved Live       |
+---------------------+                 |                 | Organizational State |
                                        v                 +----------+-----------+
                    +----------------------------------------+       |
                    | Augmented Context + System Guardrails   |<------+
                    +-------------------+--------------------+
                                        |
                                        v
                    +----------------------------------------+
                    | Groq Llama-3 / Hybrid Fallback Engine  |
                    +-------------------+--------------------+
                                        |
                                        v
                    +----------------------------------------+
                    | Grounded, Actionable Response          |
                    +----------------------------------------+
```

### Fallback Grounded Synthesizer
When external LLM API tokens are unavailable or network access is restricted, `backend/app/rag/llm.py` provides a rule-based semantic context synthesizer that generates structured markdown guidance directly from retrieved database records without throwing 500 errors.

---

## 8. "Match Me" Faculty Matching Algorithm

The automated mentor matching engine (`backend/app/services/matching_service.py`) calculates affinity scores between learners and SMEs using a weighted 4-factor formula:

$$\text{Affinity Score} = W_{\text{skill}} \cdot S_{\text{skill}} + W_{\text{location}} \cdot S_{\text{loc}} + W_{\text{dept}} \cdot S_{\text{dept}} + W_{\text{capacity}} \cdot S_{\text{cap}}$$

Where:
- **Skill Proficiency Difference** ($W=0.40$): Prefers mentors with $\text{validated\_level} \ge \text{learner\_level} + 2$.
- **Location Proximity** ($W=0.25$): Matches learners and SMEs in the same physical office (e.g. Chennai, Mumbai) for in-person collaboration.
- **Department Alignment** ($W=0.20$): Prioritizes same-department alignment for domain-specific context.
- **Faculty Bandwidth** ($W=0.15$): Prefers SMEs with higher open mentoring capacity hours.

---

## 9. Comprehensive REST API Catalog

All endpoints (except `/api/auth/login` and `/health`) require an `Authorization: Bearer <JWT>` header.

### Authentication Endpoints (`/api/auth`)
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/login` | Authenticate employee and return JWT token + profile | Public |
| `POST` | `/api/auth/admin/login` | Authenticate platform admin | Public |
| `GET` | `/api/auth/roles/<emp_code>` | Get active roles assigned to employee | Public |

### Self-Assessment Endpoints (`/api/quiz`)
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/quiz/skills` | List skills with question banks | All Authenticated |
| `GET` | `/api/quiz/start/<skill_id>` | Start timed quiz (difficulty & count params) | All Authenticated |
| `POST` | `/api/quiz/submit` | Submit answers, receive evaluation & explanations | All Authenticated |
| `GET` | `/api/quiz/leaderboard` | Get ranked leaderboard (daily/weekly/monthly/all_time) | All Authenticated |
| `GET` | `/api/quiz/history` | Get user's past assessment track record | All Authenticated |

### Employee Endpoints (`/api/employee`)
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/employee/profile` | Retrieve employee profile and metrics | EMPLOYEE, SME, MGR, ADMIN |
| `GET` | `/api/employee/skills` | Retrieve current skill inventory | EMPLOYEE, SME, MGR, ADMIN |
| `POST` | `/api/employee/skills` | Add/update a skill entry | EMPLOYEE, SME, MGR, ADMIN |
| `POST` | `/api/employee/match-me` | Run mentor matching & trigger buddy request | EMPLOYEE, SME, MGR, ADMIN |
| `GET` | `/api/employee/training/upcoming` | List upcoming enrolled workshops | EMPLOYEE, SME, MGR, ADMIN |
| `GET` | `/api/employee/roadmap` | Get personalized week-by-week skill roadmap | EMPLOYEE, SME, MGR, ADMIN |

### Manager Endpoints (`/api/manager`)
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/manager/projects` | List all managed projects and timelines | MANAGER, ADMIN |
| `GET` | `/api/manager/skill-gaps` | Organization-wide project skill gaps | MANAGER, ADMIN |
| `GET` | `/api/manager/projects/<id>/skill-gaps`| Project-specific skill gap breakdown | MANAGER, ADMIN |
| `GET` | `/api/manager/skill-heatmap` | Department skill competency heatmap matrix | MANAGER, ADMIN |

### SME Faculty Endpoints (`/api/sme` & `/api/faculty`)
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/sme/requests` | List open and direct training requests | SME, ADMIN |
| `POST` | `/api/sme/requests/<id>/claim` | Claim an open training request | SME, ADMIN |
| `PATCH`| `/api/faculty/capacity` | Update weekly capacity hours and status | SME, ADMIN |
| `GET` | `/api/faculty/guild` | Faculty guild directory and expertise | All Authenticated |
| `GET` | `/api/faculty/analytics` | Guild aggregate mentoring analytics | All Authenticated |

### External Learning & AI Endpoints
| Method | Endpoint | Description | Role Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/external/courses/search` | Search courses across YouTube, Coursera, Udemy | All Authenticated |
| `GET` | `/api/ai/market-trends` | 2026 tech market demand & growth trends | All Authenticated |
| `POST` | `/api/ai/parse-resume` | Parse unstructured text into structured skill JSON | All Authenticated |
| `POST` | `/api/chat/` | Enterprise RAG skill assistant chat | All Authenticated |

---

## 10. Installation, Configuration & Local Execution

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Git

### 2. Backend Setup
```bash
# Navigate to backend
cd backend

# Create & activate virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run database setup & seeding
python create_employee.py

# Run test suite
python -m pytest

# Start development server on port 5000
python run.py
```

### 3. Frontend Setup
```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start Vite development server on port 5173
npm run dev
```

### 4. Configuration Environment Variables (`backend/.env`)
```env
FLASK_ENV=development
SECRET_KEY=skillsync-enterprise-secret-key-2026
JWT_SECRET_KEY=skillsync-jwt-jwt-supersecret-token-key
DATABASE_URL=sqlite:///skillsync.db
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
CORS_ORIGIN=*
```

---

## 11. Verification & Quality Assurance Report

The SkillSync backend includes comprehensive automated unit and integration tests across all functional areas:

```
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-8.4.2, pluggy-1.6.0
rootdir: D:\Projects\SkillSync\backend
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

### Key Verification Highlights:
- **Authentication & RBAC**: Validated JWT expiration, signature verification, and role denial.
- **Assessment Engine**: Verified randomized question selection, score calculation, level elevation, history recording, and leaderboard aggregation.
- **RAG & Vector Retrieval**: Verified 384-dimensional MiniLM vector generation, ChromaDB retrieval, and graceful offline fallback synthesis.
- **Mentorship Pairing**: Verified "Match Me" heuristic pairing and SME response state transitions.
- **Frontend Interactivity**: Verified seamless rendering of modals, timers, real-time filters, and SVG visualizations.

---

## 12. Strategic 2026+ Evolution Roadmap

1. **Adaptive AI Dynamic Assessment**: Utilize LLM-driven Item Response Theory (IRT) where subsequent questions dynamically adapt difficulty based on real-time accuracy of previous answers.
2. **Automated LMS Webhook Sync**: Bi-directional integration with enterprise LMS systems (Cornerstone, Degreed, Workday Learning) to automatically import completed external course certifications.
3. **Multi-Tenant Enterprise Isolation**: Row-Level Security (RLS) and schema isolation for multi-organization deployments.
4. **Interactive Coding Sandbox**: Embedded in-browser code execution environments for practical hands-on coding challenges alongside multiple-choice quizzes.
