import os
import uuid
from .config import RAG_DATA_PATH
from .vector_store import add_documents


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
        if start >= len(text):
            break
    return chunks


def ingest_text_file(file_path: str) -> int:
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    chunks = chunk_text(text)
    if not chunks:
        return 0

    ids = [str(uuid.uuid4()) for _ in chunks]
    source = os.path.basename(file_path)
    metadatas = [{"source": source} for _ in chunks]

    add_documents(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    return len(chunks)


def ingest_folder() -> int:
    os.makedirs(RAG_DATA_PATH, exist_ok=True)
    total = 0

    for filename in os.listdir(RAG_DATA_PATH):
        if not (filename.lower().endswith(".txt") or filename.lower().endswith(".md")):
            continue

        file_path = os.path.join(RAG_DATA_PATH, filename)
        total += ingest_text_file(file_path)

    return total


if __name__ == "__main__":
    count = ingest_folder()
    print(f"Successfully ingested {count} chunks into ChromaDB vector store.")