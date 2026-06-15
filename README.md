# Chatbot RAG — Base de Conhecimento Pessoal

Chatbot RAG com **Google Gemini** (embeddings + LLM) e **Chroma** local. Indexe PDFs e URLs e converse com sua base pessoal.

## Requisitos

- Python 3.11+
- Node.js 20+
- Chave de API Gemini ([Google AI Studio](https://aistudio.google.com/apikey))

## Configuração

1. Copie `.env.example` para `.env` na raiz do projeto
2. Preencha `GOOGLE_API_KEY` com sua chave Gemini

## Executar

### Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

API: http://localhost:8000/docs

### Frontend (Next.js)

```powershell
cd frontend
npm run dev
```

App: http://localhost:3000

## Endpoints principais

- `GET /health` — status da API, Gemini e Chroma
- `POST /documents/upload` — upload de PDF
- `POST /ingest/url` — indexar URL
- `GET /documents` — listar fontes
- `DELETE /documents/{id}` — remover fonte
- `POST /chat` — conversa RAG (com streaming)

## Fluxo RAG

1. PDF/URL → extração de texto → chunking
2. Chunks → embeddings Gemini → Chroma
3. Pergunta → busca top-k → prompt com contexto → Gemini Flash
