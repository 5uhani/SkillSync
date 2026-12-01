from sentence_transformers import (
    SentenceTransformer
)

from .config import (
    EMBEDDING_MODEL
)


_model = None


def get_embedding_model():

    global _model

    if _model is None:

        _model = SentenceTransformer(
            EMBEDDING_MODEL
        )

    return _model


def embed_text(
    text
):

    model = get_embedding_model()

    vector = model.encode(
        text,
        normalize_embeddings=True
    )

    return vector.tolist()


def embed_documents(
    documents
):

    model = get_embedding_model()

    vectors = model.encode(
        documents,
        normalize_embeddings=True
    )

    return vectors.tolist()