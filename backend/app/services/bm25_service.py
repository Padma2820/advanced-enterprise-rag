
import re

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document


def tokenize_text(text: str) -> list[str]:
    """
    Convert text into lowercase words for keyword search.
    """
    return re.findall(r"\b\w+\b", text.lower())


def create_bm25_index(
    chunks: list[Document],
) -> BM25Okapi:
    """
    Create a BM25 keyword search index from document chunks.
    """

    if not chunks:
        raise ValueError("Cannot create BM25 index from empty documents")

    tokenized_chunks = [
        tokenize_text(chunk.page_content)
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)



def search_bm25(
    query: str,
    chunks: list[Document],
    bm25_index: BM25Okapi,
    top_k: int = 3,
    accessible_document_ids: list[int] | None = None,
) -> list[dict]:
    """
    Search only chunks belonging to authorized documents.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if not chunks:
        return []

    if accessible_document_ids is None:
        raise ValueError(
            "Accessible document IDs must be provided"
        )

    if not accessible_document_ids:
        return []

    allowed_ids = set(accessible_document_ids)

    tokenized_query = tokenize_text(query)
    scores = bm25_index.get_scores(tokenized_query)

    results = []

    for index, score in enumerate(scores):
        metadata = chunks[index].metadata
        document_id = metadata.get("document_id")

        if document_id not in allowed_ids:
            continue

        results.append({
            "content": chunks[index].page_content,
            "metadata": metadata,
            "score": float(score),
        })

    results.sort(
        key=lambda result: result["score"],
        reverse=True,
    )

    return results[:top_k]
