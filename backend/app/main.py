from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import chat, documents, ingest
from app.services.embeddings import get_embeddings
from app.services.llm import get_llm
from app.services.vectorstore import get_vectorstore

app = FastAPI(title="Chatbot RAG Pessoal", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(ingest.router)


@app.get("/health")
def health():
    status = {
        "status": "ok",
        "gemini_configured": bool(settings.google_api_key),
        "embedding_model": settings.embedding_model,
        "llm_model": settings.llm_model,
        "checks": {},
    }

    if not settings.google_api_key:
        status["status"] = "degraded"
        status["checks"]["google_api_key"] = "missing"
        return status

    try:
        get_embeddings().embed_query("healthcheck")
        status["checks"]["embeddings"] = "ok"
    except Exception as exc:
        status["status"] = "degraded"
        status["checks"]["embeddings"] = str(exc)

    try:
        get_llm()
        status["checks"]["llm"] = "configured"
    except Exception as exc:
        status["status"] = "degraded"
        status["checks"]["llm"] = str(exc)

    try:
        get_vectorstore()
        status["checks"]["chroma"] = "ok"
    except Exception as exc:
        status["status"] = "degraded"
        status["checks"]["chroma"] = str(exc)

    return status


@app.get("/")
def root():
    return {"message": "Chatbot RAG API", "docs": "/docs"}
