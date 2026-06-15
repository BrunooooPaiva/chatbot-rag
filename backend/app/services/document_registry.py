import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings


def _meta_path() -> Path:
    path = settings.resolve_path(settings.documents_meta, is_file=True)
    if not path.exists():
        path.write_text("[]", encoding="utf-8")
    return path


def list_documents() -> list[dict[str, Any]]:
    return json.loads(_meta_path().read_text(encoding="utf-8"))


def get_document(document_id: str) -> dict[str, Any] | None:
    return next((doc for doc in list_documents() if doc["id"] == document_id), None)


def save_document(record: dict[str, Any]) -> dict[str, Any]:
    documents = list_documents()
    documents.append(record)
    _meta_path().write_text(json.dumps(documents, ensure_ascii=False, indent=2), encoding="utf-8")
    return record


def update_document(document_id: str, **fields: Any) -> dict[str, Any] | None:
    documents = list_documents()
    updated = None
    for doc in documents:
        if doc["id"] == document_id:
            doc.update(fields)
            updated = doc
            break
    if updated:
        _meta_path().write_text(json.dumps(documents, ensure_ascii=False, indent=2), encoding="utf-8")
    return updated


def delete_document(document_id: str) -> dict[str, Any] | None:
    documents = list_documents()
    removed = None
    kept: list[dict[str, Any]] = []
    for doc in documents:
        if doc["id"] == document_id:
            removed = doc
        else:
            kept.append(doc)
    if removed:
        _meta_path().write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
    return removed


def new_document_record(
    *,
    name: str,
    source_type: str,
    source: str,
    status: str = "indexing",
) -> dict[str, Any]:
    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "source_type": source_type,
        "source": source,
        "status": status,
        "chunk_count": 0,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
    }
