
from sqlalchemy.orm import Session

from app.db.models import Document, DocumentPermission


def get_accessible_document_ids(
    db: Session,
    user_id: int,
) -> list[int]:
    """
    Return document IDs owned by the user or
    explicitly shared with the user.
    """

    owned_documents = (
        db.query(Document.id)
        .filter(Document.owner_id == user_id)
    )

    shared_documents = (
        db.query(DocumentPermission.document_id)
        .filter(
            DocumentPermission.user_id == user_id,
            DocumentPermission.can_read.is_(True),
        )
    )

    accessible_ids = owned_documents.union(
        shared_documents
    ).all()

    return [document_id for (document_id,) in accessible_ids]


def can_access_document(
    db: Session,
    user_id: int,
    document_id: int,
) -> bool:
    """
    Check whether a user can read a specific document.
    """

    document = (
        db.query(Document.id)
        .outerjoin(
            DocumentPermission,
            Document.id == DocumentPermission.document_id,
        )
        .filter(
            Document.id == document_id,
            (
                (Document.owner_id == user_id)
                | (
                    (DocumentPermission.user_id == user_id)
                    & (DocumentPermission.can_read.is_(True))
                )
            ),
        )
        .first()
    )

    return document is not None
