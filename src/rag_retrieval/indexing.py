"""Build (or refresh) the passage index from the clinic documents."""
import os
from typing import Dict, List

from .chunking import chunk_documents
from .documents import load_documents
from .embedding import embed
from .store import VectorStore

DEFAULT_INDEX = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "data",
    "qdrant_index",
)


def index_documents(store: VectorStore, documents: List[Dict]) -> int:
    """Chunk, embed and store every document. Returns the number of chunks written."""
    chunks = chunk_documents(documents)
    for chunk in chunks:
        store.add(chunk, embed(chunk["text"]))
    store.commit()
    return len(chunks)


def build_index(path: str = DEFAULT_INDEX) -> VectorStore:
    store = VectorStore(path)
    index_documents(store, load_documents())
    return store


if __name__ == "__main__":
    s = build_index()
    print(f"Qdrant collection at {DEFAULT_INDEX}: {s.count()} passages")
    s.close()
