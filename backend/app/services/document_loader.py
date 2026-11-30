
from pathlib import Path

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)

from langchain_core.documents import Document


def load_document(file_path: str) -> list[Document]:
    """
    Extract text from PDF, DOCX, or TXT documents.

    Returns LangChain Document objects containing:
    - page_content: extracted text
    - metadata: source file and page information
    """

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        loader = PyPDFLoader(str(path))

    elif extension == ".docx":
        loader = Docx2txtLoader(str(path))

    elif extension == ".txt":
        loader = TextLoader(
            str(path),
            encoding="utf-8",
            autodetect_encoding=True,
        )

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    documents = loader.load()

    # Add consistent source metadata
    for document in documents:
        document.metadata["source"] = path.name
        document.metadata["file_type"] = extension.lstrip(".")

    return documents
