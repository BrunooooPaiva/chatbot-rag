from datetime import datetime, timezone

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.loaders.pdf_loader import extract_pdf_text
from app.loaders.web_loader import extract_url_text
from app.services.document_registry import update_document
from app.services.vectorstore import delete_by_source_id, get_vectorstore


def _splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )


def _index_documents(source_id: str, source: str, docs: list[Document]) -> int:
    delete_by_source_id(source_id)
    chunks = _splitter().split_documents(docs)
    ingested_at = datetime.now(timezone.utc).isoformat()

    for index, chunk in enumerate(chunks):
        chunk.metadata.update(
            {
                "source_id": source_id,
                "source": source,
                "chunk_index": index,
                "ingested_at": ingested_at,
            }
        )

    if chunks:
        get_vectorstore().add_documents(chunks)

    return len(chunks)


def ingest_pdf(source_id: str, source_name: str, file_path) -> int:
    pages = extract_pdf_text(file_path)
    if not pages:
        raise ValueError("Nenhum texto encontrado no PDF")

    docs = [
        Document(page_content=page["text"], metadata={"page": page["page"]})
        for page in pages
    ]
    chunk_count = _index_documents(source_id, source_name, docs)
    update_document(source_id, status="ready", chunk_count=chunk_count)
    return chunk_count


def ingest_url(source_id: str, url: str) -> int:
    text = extract_url_text(url)
    docs = [Document(page_content=text, metadata={"page": None})]
    chunk_count = _index_documents(source_id, url, docs)
    update_document(source_id, status="ready", chunk_count=chunk_count)
    return chunk_count


def mark_document_error(source_id: str, message: str) -> None:
    update_document(source_id, status="error", error=message)
