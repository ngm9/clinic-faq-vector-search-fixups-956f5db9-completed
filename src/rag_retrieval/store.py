"""Passage store backed by a local Qdrant collection.

Qdrant runs inside this process ("local mode"): no server, no network.
Pass a folder path to keep the collection on disk, or nothing to keep it
in memory.
"""
import uuid
from typing import Dict, List, Optional

import numpy as np
from qdrant_client import QdrantClient, models

from .embedding import DIM

COLLECTION = "clinic_passages"


class VectorStore:
    def __init__(self, path: Optional[str] = None):
        self.client = QdrantClient(path=path) if path else QdrantClient(location=":memory:")
        if not self.client.collection_exists(COLLECTION):
            self.client.create_collection(
                collection_name=COLLECTION,
                vectors_config=models.VectorParams(size=DIM, distance=models.Distance.DOT),
            )

    def add(self, chunk: Dict, vector: np.ndarray) -> None:
        self.client.upsert(
            collection_name=COLLECTION,
            points=[
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=np.asarray(vector, dtype=np.float32).tolist(),
                    payload={
                        "doc_id": chunk["doc_id"],
                        "chunk_index": chunk["chunk_index"],
                        "section": chunk.get("section", ""),
                        "department": chunk.get("department", ""),
                        "text": chunk["text"],
                    },
                )
            ],
        )

    def commit(self) -> None:
        """Kept for compatibility; Qdrant writes are applied immediately."""

    def count(self) -> int:
        return self.client.count(collection_name=COLLECTION, exact=True).count

    def rows(self, department: Optional[str] = None) -> List[Dict]:
        flt = None
        if department is not None:
            flt = models.Filter(must=[models.FieldCondition(key="department", match=models.MatchValue(value=department))])
        points, _ = self.client.scroll(collection_name=COLLECTION, scroll_filter=flt, limit=10_000, with_vectors=True)
        return [{**p.payload, "embedding": np.asarray(p.vector, dtype=np.float32)} for p in points]

    def close(self) -> None:
        self.client.close()
