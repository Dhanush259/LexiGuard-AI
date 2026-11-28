import pytest
from app.core.vector_search import SimpleVectorSearch
from app.core.rag_engine import LegalRAGEngine

def test_simple_vector_search():
    searcher = SimpleVectorSearch()
    docs = [
        {"id": "D1", "title": "Indemnity Guidelines", "summary": "Covers defense and indemnity liabilities in commercial contracts"},
        {"id": "D2", "title": "Data Privacy GDPR", "summary": "Rules concerning personal identifying data breaches within 72 hours"}
    ]
    searcher.fit_and_index(docs, text_fields=["title", "summary"])
    
    results = searcher.search("personal data breach", top_k=1)
    assert len(results) == 1
    doc, score = results[0]
    assert doc["id"] == "D2"
    assert score > 0.1

def test_rag_engine_retrieval():
    rag = LegalRAGEngine()
    contexts = rag.retrieve_relevant_contexts("non-compete geographic restriction duration", top_k=2)
    assert len(contexts) > 0
    # The top context should be related to restrictive covenants or employment
    domains = [c["domain"] for c in contexts]
    assert any("Employment" in d or "Contract" in d for d in domains)
