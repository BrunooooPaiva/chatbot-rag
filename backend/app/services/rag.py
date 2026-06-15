from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.config import settings
from app.services.llm import get_llm
from app.services.vectorstore import get_vectorstore

SYSTEM_PROMPT = """Voce e um assistente pessoal de base de conhecimento.
Responda APENAS com base no contexto fornecido abaixo.
Se a resposta nao estiver no contexto, diga exatamente:
"Nao encontrei isso na sua base de conhecimento."
Responda em portugues, de forma clara e objetiva.
Quando usar informacao do contexto, mencione a fonte entre colchetes.
Para perguntas amplas sobre catalogo ou "o que vende", priorize secoes, categorias e areas comerciais presentes no contexto, depois exemplos. Deixe claro que a lista nao e exaustiva quando o catalogo for grande."""


def _format_context(results: list[tuple[Any, float]]) -> tuple[str, list[dict[str, Any]]]:
    blocks: list[str] = []
    sources: list[dict[str, Any]] = []

    for doc, score in results:
        source = doc.metadata.get("source", "desconhecido")
        page = doc.metadata.get("page")
        page_label = f", pagina {page}" if page else ""
        blocks.append(f"[Fonte: {source}{page_label}]\n{doc.page_content}")
        sources.append(
            {
                "source": source,
                "page": page,
                "score": round(score, 4),
                "snippet": doc.page_content[:240],
            }
        )

    return "\n\n---\n\n".join(blocks), sources


def _is_broad_catalog_query(query: str) -> bool:
    normalized = query.lower()
    markers = (
        "quais produtos",
        "que produtos",
        "o que vende",
        "o que a ",
        "catalogo",
        "catálogo",
        "linha de produtos",
        "vende na",
        "vendidos",
    )
    return any(marker in normalized for marker in markers)


def _chunk_key(doc: Any) -> tuple[str, int]:
    return (
        str(doc.metadata.get("source_id", doc.metadata.get("source", ""))),
        int(doc.metadata.get("chunk_index", -1)),
    )


def _merge_results(*groups: list[tuple[Any, float]]) -> list[tuple[Any, float]]:
    merged: list[tuple[Any, float]] = []
    seen: set[tuple[str, int]] = set()
    for group in groups:
        for doc, score in group:
            key = _chunk_key(doc)
            if key in seen:
                continue
            seen.add(key)
            merged.append((doc, score))
    merged.sort(key=lambda item: item[1], reverse=True)
    return merged


def _filter_results(results: list[tuple[Any, float]]) -> list[tuple[Any, float]]:
    filtered = [
        (doc, score)
        for doc, score in results
        if score >= settings.similarity_threshold
    ]
    if not filtered and results and results[0][1] >= 0.45:
        return [results[0]]
    return filtered


def retrieve_context(query: str) -> tuple[str, list[dict[str, Any]]]:
    store = get_vectorstore()
    primary = store.similarity_search_with_relevance_scores(query, k=settings.top_k)

    if _is_broad_catalog_query(query):
        overview = store.similarity_search_with_relevance_scores(
            "secoes categorias areas comerciais resumo executivo catalogo produtos fabricantes",
            k=settings.top_k,
        )
        results = _merge_results(primary, overview)[: settings.top_k]
    else:
        results = primary

    filtered = _filter_results(results)
    if not filtered:
        return "", []
    return _format_context(filtered)


def build_messages(
    message: str,
    history: list[dict[str, str]] | None = None,
) -> tuple[list, list[dict[str, Any]]]:
    context, sources = retrieve_context(message)
    if not context:
        return (
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=message),
            ],
            [],
        )

    prompt = f"""Contexto recuperado:
{context}

Pergunta do usuario:
{message}"""

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for item in history or []:
        role = item.get("role")
        content = item.get("content", "")
        if role == "assistant":
            messages.append(AIMessage(content=content))
        elif role == "user":
            messages.append(HumanMessage(content=content))
    messages.append(HumanMessage(content=prompt))
    return messages, sources


def generate_answer(message: str, history: list[dict[str, str]] | None = None) -> dict[str, Any]:
    messages, sources = build_messages(message, history)
    if not sources:
        return {
            "answer": "Nao encontrei isso na sua base de conhecimento.",
            "sources": [],
        }

    response = get_llm().invoke(messages)
    return {
        "answer": response.content,
        "sources": sources,
    }


async def stream_answer(message: str, history: list[dict[str, str]] | None = None):
    messages, sources = build_messages(message, history)
    if not sources:
        yield {
            "type": "token",
            "content": "Nao encontrei isso na sua base de conhecimento.",
        }
        yield {"type": "sources", "sources": []}
        yield {"type": "done"}
        return

    llm = get_llm()
    async for chunk in llm.astream(messages):
        if chunk.content:
            yield {"type": "token", "content": chunk.content}
    yield {"type": "sources", "sources": sources}
    yield {"type": "done"}
