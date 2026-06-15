from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import settings
from app.services.document_registry import (
    delete_document,
    get_document,
    list_documents,
    new_document_record,
    save_document,
)
from app.services.ingest import ingest_pdf, mark_document_error
from app.services.vectorstore import delete_by_source_id

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("")
def get_documents():
    return list_documents()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Envie um arquivo PDF")

    documents_dir = settings.resolve_path(settings.documents_dir)
    record = new_document_record(
        name=file.filename,
        source_type="pdf",
        source=file.filename,
    )
    save_document(record)

    destination = documents_dir / f"{record['id']}.pdf"
    content = await file.read()
    destination.write_bytes(content)

    try:
        chunk_count = ingest_pdf(record["id"], file.filename, destination)
    except Exception as exc:
        mark_document_error(record["id"], str(exc))
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    updated = get_document(record["id"])
    return {
        "document": updated,
        "chunk_count": chunk_count,
    }


@router.delete("/{document_id}")
def remove_document(document_id: str):
    record = delete_document(document_id)
    if not record:
        raise HTTPException(status_code=404, detail="Documento nao encontrado")

    delete_by_source_id(document_id)

    if record.get("source_type") == "pdf":
        pdf_path = settings.resolve_path(settings.documents_dir) / f"{document_id}.pdf"
        if pdf_path.exists():
            pdf_path.unlink()

    return {"deleted": True, "id": document_id}
