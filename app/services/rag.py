# app/services/rag.py
from typing import List
from app.core.qdrant_db import get_vector_retriever
from prompt import prompt_template
from services.llm import call_gemini
import logging

logger = logging.getLogger("app.services.rag")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    logger.addHandler(h)

async def answer_query(query: str, k: int = 5, max_tokens: int = 512) -> str:
    retriever = get_vector_retriever(k=k)
    # LangChain retriever usually has get_relevant_documents
    docs = []
    try:
        if hasattr(retriever, "get_relevant_documents"):
            docs = retriever.get_relevant_documents(query)
        elif hasattr(retriever, "retrieve"):
            docs = retriever.retrieve(query)
        else:
            logger.error("Retriever has no known retrieve method.")
            docs = []
    except Exception as e:
        logger.error("Retriever failed: %s", e, exc_info=True)
        docs = []

    ctx_pieces = []
    for d in docs:
        meta = getattr(d, "metadata", {}) or {}
        title = meta.get("title", "")
        url = meta.get("url", "")
        text = getattr(d, "page_content", "") or str(d)
        # Keep excerpts only — truncate if extremely long
        excerpt = text.strip()
        if len(excerpt) > 1500:
            excerpt = excerpt[:1500] + " ... (truncated)"
        ctx_pieces.append(f"Title: {title}\nURL: {url}\nContent:\n{excerpt}\n---")

    context = "\n".join(ctx_pieces) if ctx_pieces else "No context retrieved."

    formatted = prompt_template.format(context=context, question=query)
    logger.debug("Formatted prompt length: %d", len(formatted))
    # Call LLM
    answer = await call_gemini(formatted, max_tokens=max_tokens)
    return answer
