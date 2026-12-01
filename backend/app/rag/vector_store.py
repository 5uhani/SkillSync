import chromadb
from .config import VECTOR_DB_PATH
from .embeddings import embed_text, embed_documents

_client = None
_collection = None


def get_collection():
    global _client
    global _collection

    if _client is None:
        _client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

    if _collection is None:
        _collection = _client.get_or_create_collection(
            name="skillsync_knowledge",
            metadata={"hnsw:space": "cosine"}
        )

    return _collection


def add_documents(ids: list[str], documents: list[str], metadatas: list[dict] = None):
    """Explicitly computes embeddings using SentenceTransformer and inserts into ChromaDB."""
    collection = get_collection()
    embeddings = embed_documents(documents)
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )


def search(query: str, n_results: int = 5):
    """Explicitly embeds query string using SentenceTransformer and queries ChromaDB."""
    try:
        collection = get_collection()
        query_vector = embed_text(query)
        return collection.query(
            query_embeddings=[query_vector],
            n_results=n_results
        )
    except Exception:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}