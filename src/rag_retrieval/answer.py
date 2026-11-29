from typing import Dict, Optional

from .context import build_context
from .indexing import DEFAULT_INDEX, build_index
from .retrieval import search
from .store import VectorStore


def answer_query(
    query: Optional[str],
    top_k: int = 3,
    department: Optional[str] = None,
    store: Optional[VectorStore] = None,
) -> Dict:
    query_text = "" if query is None else str(query)
    if not query_text.strip() or top_k <= 0:
        return {"query": query_text, "results": [], "context": ""}
    own_store = store is None
    if own_store:
        store = build_index(DEFAULT_INDEX)
    try:
        results = search(store, query_text, top_k=top_k, department=department)
    finally:
        if own_store:
            store.close()
    return {"query": query_text, "results": results, "context": build_context(results)}
