from langchain_chroma import Chroma

from app.config import settings
from app.services.embeddings import get_embeddings

_vectorstore: Chroma | None = None


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        persist_dir = str(settings.resolve_path(settings.chroma_persist_dir))
        _vectorstore = Chroma(
            collection_name=settings.collection_name,
            embedding_function=get_embeddings(),
            persist_directory=persist_dir,
        )
    return _vectorstore


def delete_by_source_id(source_id: str) -> None:
    store = get_vectorstore()
    store._collection.delete(where={"source_id": source_id})
