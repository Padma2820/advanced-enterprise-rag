
from pathlib import Path

import chromadb
from langchain_core.documents import Document

from app.services.embedding_service import get_embedding_model

CHROMA_DIR = Path("chroma_db")
COLLECTION_NAME = "enterprise_documents"


def get_chroma_collection():
    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR)
    )

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )


def add_documents(
    chunks: list[Document],
    document_id: int,
    user_id: int,
):
    if not chunks:
        return 0

    collection = get_chroma_collection()
    embedding_model = get_embedding_model()

    texts = [chunk.page_content for chunk in chunks]

    embeddings = embedding_model.embed_documents(texts)

    ids = [
        f"doc_{document_id}_chunk_{i}"
        for i in range(len(chunks))
    ]

    metadatas = []

    for i, chunk in enumerate(chunks):
        metadata = {
            **chunk.metadata,
            "document_id": document_id,
            "owner_id": user_id,
            "chunk_index": i,
        }

        # Chroma metadata values must be supported scalar types.
        metadatas.append({
            key: value
            for key, value in metadata.items()
            if isinstance(value, (str, int, float, bool))
        })

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)



def search_documents(
    query: str,
    user_id: int,
    n_results: int = 3,
    accessible_document_ids: list[int] | None = None,
):
    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if accessible_document_ids is None:
        raise ValueError(
            "Accessible document IDs must be provided"
        )

    if not accessible_document_ids:
        return []

    collection = get_chroma_collection()

    total_records = collection.count()

    if total_records == 0:
        return []

    embedding_model = get_embedding_model()
    query_embedding = embedding_model.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, total_records),
        where={
    "document_id": {
        "$in": accessible_document_ids
    }
},
        include=["documents", "metadatas", "distances"],
    )

    search_results = []

    for i in range(len(results["ids"][0])):
        search_results.append({
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
        })

    return search_results
