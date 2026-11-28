import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.core.vector_search import SimpleVectorSearch
from app.config import settings

class LegalRAGEngine:
    """
    Retrieval-Augmented Generation (RAG) engine specialized for legal doctrines,
    statutes, contract risk guidelines, and case precedents.
    """
    
    def __init__(self, statutes_path: Optional[Path] = None):
        self.statutes_path = statutes_path or settings.STATUTES_FILE
        self.vector_search = SimpleVectorSearch()
        self.statutes: List[Dict[str, Any]] = []
        self._load_and_index()
        
    def _load_and_index(self):
        """Load statutes from JSON and index them into the vector space."""
        if not self.statutes_path.exists():
            print(f"[Warning] Statutes file not found at {self.statutes_path}")
            return
            
        with open(self.statutes_path, "r", encoding="utf-8") as f:
            self.statutes = json.load(f)
            
        self.vector_search.fit_and_index(
            self.statutes,
            text_fields=["domain", "title", "code_reference", "keywords", "summary", "analysis_guidance"]
        )
        print(f"[Info] Successfully indexed {len(self.statutes)} legal statutes in RAG Engine.")

    def retrieve_relevant_contexts(self, query: str, top_k: int = 3, min_score: float = 0.01) -> List[Dict[str, Any]]:
        """Retrieve top-k relevant statutory contexts, dropping zero-relevance matches."""
        top_k = max(1, min(int(top_k or 3), 10))
        results = self.vector_search.search(query, top_k=top_k)
        contexts = []
        for doc, score in results:
            if score < min_score:
                continue
            contexts.append({
                "id": doc.get("id"),
                "domain": doc.get("domain"),
                "title": doc.get("title"),
                "code_reference": doc.get("code_reference"),
                "summary": doc.get("summary"),
                "analysis_guidance": doc.get("analysis_guidance"),
                "standard_mitigation": doc.get("standard_mitigation"),
                "similarity_score": score
            })
        return contexts

    def format_rag_prompt(self, user_query: str, contexts: List[Dict[str, Any]]) -> str:
        """Format the augmented prompt containing legal citations and context."""
        context_str = ""
        for i, ctx in enumerate(contexts, 1):
            context_str += f"""
[CITATION {i}]
ID: {ctx['id']}
Domain: {ctx['domain']}
Reference: {ctx['code_reference']}
Principle: {ctx['title']}
Doctrine: {ctx['summary']}
Recommended Mitigation: {ctx['standard_mitigation']}
"""
        
        prompt = f"""You are LexiGuard AI, an expert legal advisory intelligence system.
Analyze the following user query in light of the retrieved statutory authorities.

RETRIEVED LEGAL CONTEXT & AUTHORITIES:
{context_str}

USER QUERY:
"{user_query}"

Provide a structured, rigorous, and professional legal analysis including:
1. Executive Legal Summary
2. Statutory & Doctrinal Analysis (citing the above references)
3. Risk Assessment & Key Vulnerabilities
4. Recommended Actions & Redlining Guidance
5. Standard Legal Disclaimer (LexiGuard is an AI advisory tool and does not establish an attorney-client relationship).
"""
        return prompt

# Singleton instance
rag_engine = LegalRAGEngine()
