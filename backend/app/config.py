from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    google_api_key: str = ""
    embedding_model: str = "gemini-embedding-001"
    llm_model: str = "gemini-2.5-flash"

    chroma_persist_dir: str = "./backend/data/chroma"
    collection_name: str = "personal_kb"
    documents_dir: str = "./backend/data/documents"
    documents_meta: str = "./backend/data/documents.json"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k: int = 10
    similarity_threshold: float = 0.55

    backend_port: int = 8000

    def resolve_path(self, value: str, *, is_file: bool = False) -> Path:
        path = Path(value)
        if not path.is_absolute():
            root = Path(__file__).resolve().parents[2]
            path = root / value.removeprefix("./")
        if is_file:
            path.parent.mkdir(parents=True, exist_ok=True)
        else:
            path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
