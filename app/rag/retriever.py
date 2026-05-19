import re
from typing import Any, Dict, List, Optional, Tuple

from app.llm.factory import LLMFactory
from app.rag.vectordb import load_vector_store

WORD_RE = re.compile(r"\w+")


def _normalize_text(text: str) -> List[str]:
    return WORD_RE.findall(text.lower())


def _keyword_overlap_score(query: str, text: str) -> float:
    query_tokens = _normalize_text(query)
    if not query_tokens:
        return 0.0

    text_tokens = set(_normalize_text(text))
    matches = sum(1 for token in query_tokens if token in text_tokens)
    return matches / len(query_tokens)


def rewrite_query(query: str, provider: Optional[str] = None) -> str:
    cleaned = query.strip()
    if not cleaned or not provider:
        return cleaned

    try:
        llm = LLMFactory.get_llm(provider)
        messages = [
            {
                "role": "system",
                "content": "You are a query rewriting assistant. Convert a follow-up question into a standalone search query for document retrieval. Keep it concise and keep the meaning."
            },
            {
                "role": "user",
                "content": f"Rewrite this question for document retrieval:\n\n{cleaned}\n\nStandalone query:" 
            }
        ]

        response = llm.generate(messages)
        rewritten = response.get("content", "").strip()
        if not rewritten:
            return cleaned

        rewritten = rewritten.splitlines()[0].strip(' "\'')
        return rewritten or cleaned

    except Exception:
        return cleaned


def rerank_documents(
    query: str,
    results: List[Tuple[object, float]],
    top_k: int = 3
):
    scored = []

    for item in results:
        if isinstance(item, tuple) and len(item) == 2:
            doc, score = item
        else:
            doc = item
            score = None

        lexical = _keyword_overlap_score(query, doc.page_content)
        if score is None:
            combined = lexical
        else:
            combined = (float(score) * 0.7) + (lexical * 0.3)

        scored.append((combined, doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def retrieve_context(
    conversation_id: int,
    query: str,
    provider: Optional[str] = None,
    strategy: str = "advanced",
    filters: Optional[Dict[str, Any]] = None
):

    vectordb = load_vector_store(conversation_id)
    if vectordb is None:
        return ""

    cleaned_query = query.strip()
    if strategy in ("advanced", "rerank", "hybrid"):
        cleaned_query = rewrite_query(cleaned_query, provider)

    try:
        results = vectordb.similarity_search_with_score(
            cleaned_query,
            k=6,
            filter=filters
        )
        docs = rerank_documents(
            cleaned_query,
            results,
            top_k=3
        )
    except Exception:
        docs = vectordb.similarity_search(
            cleaned_query,
            k=3,
            filter=filters
        )

    return "\n\n".join([doc.page_content for doc in docs])