import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Zero-setup default: a local SQLite file next to config.py (matches the README).
DEFAULT_DATABASE_URL = "sqlite:///" + os.path.join(BASE_DIR, "skillsync.db").replace("\\", "/")
DATABASE_URL = os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL

# Managed hosts (Render, Heroku...) hand out "postgres://" or "postgresql://" URLs.
# Normalise them to the psycopg (v3) driver that requirements.txt installs.
for _prefix in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(_prefix):
        DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len(_prefix):]
        break


def _engine_options(url):
    # pool_size / max_overflow are not valid for SQLite, so only set them for server DBs.
    if url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    return {
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "pool_size": 10,
        "max_overflow": 20,
    }


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "skillsync_production_secret_key_at_least_32_bytes_long_2026")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = _engine_options(DATABASE_URL)

    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "skillsync_jwt_super_secret_key_at_least_32_bytes_long_2026"
    )

    RAG_DATA_PATH = os.getenv("RAG_DATA_PATH", "rag_data")
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "vector_db")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload limit


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    JWT_SECRET_KEY = "test_jwt_super_secret_key_at_least_32_bytes_long_2026"
    VECTOR_DB_PATH = "vector_db"