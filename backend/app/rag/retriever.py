from .vector_store import search


def retrieve(question: str, n_results: int = 5):
    results = search(query=question, n_results=n_results)

    documents = results.get("documents", [[]])
    metadatas = results.get("metadatas", [[]])
    distances = results.get("distances", [[]])

    return {
        "documents": documents[0] if documents else [],
        "metadatas": metadatas[0] if metadatas else [],
        "distances": distances[0] if distances else []
    }


def build_semantic_context(question: str, n_results: int = 5) -> tuple[str, list[dict]]:
    retrieval = retrieve(question, n_results)
    documents = retrieval["documents"]
    metadatas = retrieval["metadatas"]
    distances = retrieval["distances"]

    if not documents:
        return "No relevant documentation found in ChromaDB knowledge base.", []

    context_parts = []
    sources = []
    for idx, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances), start=1):
        src_name = meta.get("source", "Knowledge Base") if meta else "Knowledge Base"
        context_parts.append(f"[Document {idx} - Source: {src_name}]\n{doc}")
        sources.append({
            "text": doc,
            "metadata": meta,
            "distance": round(float(dist), 4) if dist is not None else None
        })

    return "\n\n".join(context_parts), sources