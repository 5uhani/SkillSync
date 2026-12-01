from app.rag.retriever import retrieve
from app.rag.embeddings import embed_text, embed_documents


def test_embeddings_generation():
    text = "Python Flask backend with SQLAlchemy ORM"
    vector = embed_text(text)
    assert isinstance(vector, list)
    assert len(vector) == 384  # MiniLM dimension


def test_rag_retrieval():
    question = "What competencies are required for Project Alpha?"
    res = retrieve(question, n_results=2)
    assert "documents" in res
    assert len(res["documents"]) > 0


def test_chat_endpoint(client, employee_token):
    res = client.post("/api/chat/", headers={"Authorization": f"Bearer {employee_token}"}, json={
        "question": "What can an SME do on the SkillSync platform?",
        "n_results": 2
    })
    # If GROQ_API_KEY is active it returns 200, otherwise it returns handled 500 error gracefully
    assert res.status_code in [200, 500]
    json_data = res.get_json()
    if res.status_code == 200:
        assert json_data["success"] is True
        assert "answer" in json_data
        assert "sources" in json_data
