from app.rag.retriever import (
    retrieve
)


question = (
    "What can an SME do in SkillSync?"
)


result = retrieve(
    question,
    n_results=3
)


print()
print("=" * 60)
print("RAG SEARCH RESULTS")
print("=" * 60)


for index, document in enumerate(
    result["documents"],
    start=1
):

    print()
    print(
        f"RESULT {index}"
    )

    print(
        document
    )

    print(
        "-" * 60
    )