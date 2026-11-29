from typing import Dict, List, Optional

from .embedding import embed
from .store import COLLECTION, VectorStore


def search(
    store: VectorStore,
    query: str,
    top_k: int = 3,
    department: Optional[str] = None,
) -> List[Dict]:
    query_vec = embed(query)
    if top_k <= 0 or not query_vec.any():
        return []
    hits = store.client.query_points(
        collection_name=COLLECTION,
        query=query_vec.tolist(),
        limit=top_k,
        with_payload=True,
    ).points
    results = [{**hit.payload, "score": float(hit.score)} for hit in hits if hit.score > 0]
    if department is not None:
        results = [item for item in results if item["department"] == department]
    return results
