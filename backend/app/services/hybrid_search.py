
from sqlalchemy.orm import Session

from app.services.bm25_service import search_bm25
from app.services.vector_store import search_documents
from app.services.reranker import rerank_documents
from app.services.permission_service import (
    get_accessible_document_ids,
)


def reciprocal_rank_fusion(
    ranked_lists: list[list[dict]],
    k: int = 60,
) -> list[dict]:

    fused_scores = {}
    fused_results = {}

    for ranked_list in ranked_lists:
        for rank, result in enumerate(ranked_list, start=1):

            metadata = result.get("metadata", {})

            # Identify chunks using document and chunk IDs.
            result_key = (
                metadata.get("document_id"),
                metadata.get("chunk_index"),
            )

            if result_key == (None, None):
                result_key = result.get(
                    "id", result["content"]
                )

            fused_scores[result_key] = (
                fused_scores.get(result_key, 0)
                + 1 / (k + rank)
            )

            fused_results[result_key] = result

    sorted_keys = sorted(
        fused_scores,
        key=lambda key: fused_scores[key],
        reverse=True,
    )

    return [
        {
            **fused_results[key],
            "rrf_score": fused_scores[key],
        }
        for key in sorted_keys
    ]


def hybrid_search(
    query: str,
    chunks: list,
    bm25_index,
    user_id: int,
    db: Session,
    top_k: int = 3,
) -> list[dict]:

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    # Step 1: Get authorized document IDs from MySQL.
    accessible_document_ids = get_accessible_document_ids(
        db=db,
        user_id=user_id,
    )

    if not accessible_document_ids:
        return []

    # Step 2: BM25 search with permission filtering.
    bm25_results = search_bm25(
        query=query,
        chunks=chunks,
        bm25_index=bm25_index,
        top_k=10,
        accessible_document_ids=accessible_document_ids,
    )

    # Step 3: ChromaDB vector search with permission filtering.
    vector_results = search_documents(
        query=query,
        user_id=user_id,
        n_results=10,
        accessible_document_ids=accessible_document_ids,
    )

    # Step 4: Combine results.
    fused_results = reciprocal_rank_fusion(
        [bm25_results, vector_results]
    )

    if not fused_results:
        return []

    # Step 5: Rerank authorized results.
    reranked_results = rerank_documents(
        query=query,
        documents=fused_results,
        top_k=top_k,
    )

    return reranked_results
