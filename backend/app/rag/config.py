import os

from dotenv import load_dotenv


load_dotenv()


RAG_DATA_PATH = os.getenv(
    "RAG_DATA_PATH",
    "rag_data"
)

VECTOR_DB_PATH = os.getenv(
    "VECTOR_DB_PATH",
    "vector_db"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "all-MiniLM-L6-v2"
)