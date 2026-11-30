
from sqlalchemy.orm import Session

from app.db.models import Document, DocumentChunk
from app.services.document_loader import load_document
from app.services.chunking import split_documents
from app.services.vector_store import (
    add_documents,
    get_chroma_collection,
)


def ingest_document(
    db: Session,
    document: Document,
) -> int:
    """
    Extract, chunk, embed and store an uploaded document.
    Store chunk metadata in MySQL and vectors in ChromaDB.
    """

    document_id = document.id
    chroma_collection = get_chroma_collection()

    try:
        # 1. Extract document text.
        pages = load_document(document.file_path)

        if not pages:
            raise ValueError("No text could be extracted")

        # 2. Split extracted text into chunks.
        chunks = split_documents(
            pages,
            chunk_size=800,
            chunk_overlap=120,
        )

        if not chunks:
            raise ValueError("Document produced no chunks")

        # 3. Attach actual MySQL document ID.
        for index, chunk in enumerate(chunks):
            chunk.metadata["document_id"] = document_id
            chunk.metadata["owner_id"] = document.owner_id
            chunk.metadata["chunk_index"] = index

        # 4. Generate embeddings and store in ChromaDB.
        count = add_documents(
            chunks=chunks,
            document_id=document_id,
            user_id=document.owner_id,
        )

        # 5. Store chunk records in MySQL.
        for index, chunk in enumerate(chunks):
            chroma_id = f"doc_{document_id}_chunk_{index}"

            db.add(
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=index,
                    chunk_text=chunk.page_content,
                    page_number=chunk.metadata.get("page"),
                    chroma_id=chroma_id,
                )
            )

        # 6. Update document processing status.
        document.status = "processed"

        db.commit()

        return count

    except Exception:
        db.rollback()

        # Remove vectors if MySQL persistence fails.
        chroma_collection.delete(
            where={"document_id": document_id}
        )

        raise
