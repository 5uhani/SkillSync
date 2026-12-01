# SkillSync — Backend

SkillSync is an enterprise employee skill-development and training management platform. It pairs employee competencies, skill gaps, and project requirements with Subject Matter Experts (SMEs), personalized roadmaps, and an intelligent Hybrid RAG AI assistant.

---

## System Architecture

```text
                               +-------------------------------------+
                               |           Frontend Client           |
                               +------------------+------------------+
                                                  |
                                                  | REST API + JWT
                                                  v
                               +-------------------------------------+
                               |         Flask Backend (PC1)         |
                               |  - JWT Role Auth & Middleware       |
                               |  - Pydantic Validation & bcrypt     |
                               |  - Resume & Skill Extraction        |
                               |  - Training & Mentoring Services    |
                               |  - Hybrid Context Builder           |
                               +---------+-----------------+---------+
                                         |                 |
                              SQLAlchemy |                 | ChromaDB Vectors
                                         v                 v
                       +-------------------+   +-----------------------+
                       | PostgreSQL (PC2)  |   |    ChromaDB (PC1)     |
                       | - Users & Roles   |   | - Technical Guides    |
                       | - Skills & Gaps   |   | - Course Curricula    |
                       | - Training & SMEs |   +-----------+-----------+
                       +-------------------+               |
                                                           v
                                               +-----------------------+
                                               | Sentence Transformers |
                                               |   all-MiniLM-L6-v2    |
                                               +-----------+-----------+
                                                           |
                                                           v
                                               +-----------------------+
                                               |       Groq LLM        |
                                               |     gpt-oss-120b      |
                                               +-----------------------+
