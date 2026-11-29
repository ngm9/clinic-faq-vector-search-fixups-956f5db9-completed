from rag_retrieval.answer import answer_query
from rag_retrieval.chunking import chunk_documents, chunk_text
from rag_retrieval.context import build_context
from rag_retrieval.documents import load_documents
from rag_retrieval.embedding import embed
from rag_retrieval.indexing import index_documents
from rag_retrieval.retrieval import search
from rag_retrieval.store import VectorStore


def fresh_store():
    store = VectorStore()
    index_documents(store, load_documents())
    return store


def test_chunking_preserves_all_text():
    text = "abcdefghijklmnopqrstuvwxyz0123456789"
    chunks = chunk_text(text, chunk_size=10, overlap=4)
    assert all(len(piece) > 0 for piece in chunks)
    assert chunks[0] == text[:10]
    assert chunks[-1].endswith(text[-1])
    assert set(text).issubset(set("".join(chunks)))


def test_chunking_applies_overlap():
    text = "0123456789abcdefghij"
    chunks = chunk_text(text, chunk_size=10, overlap=4)
    assert len(chunks) >= 2
    assert chunks[0][-4:] == chunks[1][:4]


def test_reindexing_does_not_duplicate_passages():
    documents = load_documents()
    store = VectorStore()
    first = index_documents(store, documents)
    index_documents(store, documents)
    assert store.count() == first == len(chunk_documents(documents))
    results = search(store, "refund overpayment", top_k=5)
    keys = [(r["doc_id"], r["chunk_index"]) for r in results]
    assert len(keys) == len(set(keys))


def test_department_filter_returns_full_results():
    store = fresh_store()
    results = search(store, "patients request days", top_k=3, department="records")
    assert len(results) == 3
    assert all(r["department"] == "records" for r in results)


def test_similarity_prefers_closest_match_over_longest():
    store = VectorStore()
    short = {"doc_id": "short", "chunk_index": 0, "section": "fees", "department": "x",
             "text": "Late cancellation fee applies."}
    long_text = ("Late cancellation rules: a late cancellation within one day, or a late arrival, "
                 "means the visit is marked late; staff record each late cancellation in the clinic "
                 "calendar and the front desk follows up with patients by phone.")
    long = {"doc_id": "long", "chunk_index": 0, "section": "rules", "department": "x", "text": long_text}
    for chunk in (short, long):
        store.add(chunk, embed(chunk["text"]))
    store.commit()
    results = search(store, "late cancellation fee", top_k=2)
    assert results[0]["doc_id"] == "short"


def test_context_contains_citation_markers():
    store = fresh_store()
    results = search(store, "refund overpayment billing", top_k=2)
    assert results
    context = build_context(results)
    for item in results:
        assert "[{}:{}]".format(item["doc_id"], item["section"]) in context


def test_empty_query_returns_safe_result():
    for query in ("", None, "   "):
        result = answer_query(query, top_k=3, store=VectorStore())
        assert result["results"] == []
        assert result["context"] == ""
