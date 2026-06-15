from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from app.services.document_registry import (
    get_document,
    new_document_record,
    save_document,
)
from app.services.ingest import ingest_url, mark_document_error

router = APIRouter(prefix="/ingest", tags=["ingest"])


class UrlIngestRequest(BaseModel):
    url: HttpUrl


@router.post("/url")
def ingest_from_url(payload: UrlIngestRequest):
    url = str(payload.url)
    record = new_document_record(
        name=url,
        source_type="url",
        source=url,
    )
    save_document(record)

    try:
        chunk_count = ingest_url(record["id"], url)
    except Exception as exc:
        mark_document_error(record["id"], str(exc))
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    updated = get_document(record["id"])
    return {
        "document": updated,
        "chunk_count": chunk_count,
    }
