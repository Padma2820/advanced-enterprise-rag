
from functools import lru_cache

from sentence_transformers import CrossEncoder


MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


@lru_cache(maxsize=1)
def get_reranker():
    """
    Load the cross-encoder model once.
    """
    return CrossEncoder(
        MODEL_NAME,
        device="cpu",
    )


def rerank_documents(
    query: str,
    documents: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """
    Rerank retrieved documents based on query relevance.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not documents:
        return []

    pairs = [
        (query, document["content"])
        for document in documents
    ]

    scores = get_reranker().predict(pairs)

    reranked_results = []

    for document, score in zip(documents, scores):
        reranked_results.append({
            **document,
            "rerank_score": float(score),
        })

    reranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True,
    )

    return reranked_results[:top_k]
