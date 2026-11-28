import os
import json
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional
from app.config import settings

class LLMGateway:
    """
    Multi-Provider LLM Gateway with seamless offline/local fallback.
    Supports:
    - 'local': Zero-dependency legal heuristic synthesizer (Default, runs anywhere offline)
    - 'gemini': Google Gemini API
    - 'openai': OpenAI GPT-4o / GPT-3.5 API
    - 'ollama': Local Ollama service
    """

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()
        self.gemini_key = settings.GEMINI_API_KEY
        self.openai_key = settings.OPENAI_API_KEY
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL

    def generate_legal_opinion(
        self,
        query: str,
        retrieved_contexts: List[Dict[str, Any]],
        system_instructions: Optional[str] = None
    ) -> Dict[str, Any]:
        """Routes query to configured LLM or executes local high-fidelity legal synthesizer."""
        
        provider = self.provider
        # If cloud provider specified without key, gracefully fall back to local
        if provider == "gemini" and not self.gemini_key:
            provider = "local"
        elif provider == "openai" and not self.openai_key:
            provider = "local"

        if provider == "gemini":
            try:
                return self._call_gemini(query, retrieved_contexts)
            except Exception as e:
                print(f"[LLM Gateway] Gemini API failed: {e}. Falling back to Local engine.")
                return self._local_legal_synthesizer(query, retrieved_contexts, fallback_reason=str(e))

        elif provider == "openai":
            try:
                return self._call_openai(query, retrieved_contexts)
            except Exception as e:
                print(f"[LLM Gateway] OpenAI API failed: {e}. Falling back to Local engine.")
                return self._local_legal_synthesizer(query, retrieved_contexts, fallback_reason=str(e))

        elif provider == "ollama":
            try:
                return self._call_ollama(query, retrieved_contexts)
            except Exception as e:
                print(f"[LLM Gateway] Ollama failed: {e}. Falling back to Local engine.")
                return self._local_legal_synthesizer(query, retrieved_contexts, fallback_reason=str(e))

        # Default: Local intelligent heuristic synthesizer
        return self._local_legal_synthesizer(query, retrieved_contexts)

    def _local_legal_synthesizer(
        self,
        query: str,
        retrieved_contexts: List[Dict[str, Any]],
        fallback_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Pure-Python offline legal synthesis engine.
        Constructs an analytical legal memorandum based on retrieved doctrines and statutory citations.
        """
        q_lower = query.lower()

        # Identify primary domain and relevant authorities
        if retrieved_contexts:
            top_ctx = retrieved_contexts[0]
            domain = top_ctx.get("domain", "General Commercial Law")
            code_ref = top_ctx.get("code_reference", "General Legal Principles")
            doctrine_title = top_ctx.get("title", "Standard Legal Doctrine")
            summary = top_ctx.get("summary", "")
            mitigation = top_ctx.get("standard_mitigation", "")
        else:
            domain = "General Contract & Commercial Law"
            code_ref = "Uniform Commercial Code & Restatements"
            doctrine_title = "General Principles of Contract Enforceability"
            summary = "No statute in the library matched this question closely, so this memorandum states general contract principles only: contracts require mutual assent, lawful consideration, and balanced remedies to be enforceable."
            mitigation = "Ensure mutual terms and explicit risk allocations."

        # Risk indicator calculation
        high_risk_triggers = ["indemnify", "unlimited", "termination", "non-compete", "patent", "liability", "damages", "breach", "lawsuit", "sue"]
        risk_hits = [t for t in high_risk_triggers if t in q_lower]
        if len(risk_hits) >= 2 or (retrieved_contexts and retrieved_contexts[0].get("similarity_score", 0) > 0.4):
            risk_assessment = "MODERATE TO HIGH RISK"
            urgency = "Prioritize contractual revision and legal review prior to execution."
        else:
            risk_assessment = "LOW TO MODERATE RISK"
            urgency = "Standard commercial prudence and adherence to statutory formalities recommended."

        response_text = f"""### Legal advisory memorandum

**Domain:** {domain}  
**Governing Authority:** {code_ref}  
**Risk Level:** `{risk_assessment}`  

---

#### 1. Executive Summary
Regarding your inquiry concerning **"{query.strip()}"**:
Under prevailing {domain} principles, legal rights and obligations must be examined in accordance with recognized statutory standards and common law doctrines. The governing doctrine—*{doctrine_title}*—indicates that {summary.lower()}

#### 2. Statutory Analysis & Case Authorities
- **Primary Reference:** `{code_ref}`
- **Substantive Rule:** {summary}
- **Applicability Assessment:** When contractual language or business actions touch upon this area, courts evaluate procedural fairness, mutuality of obligation, and public policy restrictions. Terms that impose unconscionable burdens or fail to provide adequate cure mechanisms are subject to judicial modification or invalidation.

#### 3. Vulnerability & Risk Assessment
- **Identified Exposure Points:** {', '.join(risk_hits).title() if risk_hits else 'Standard contractual obligations'}
- **Strategic Considerations:** {urgency}
- Failure to delineate clear dispute resolution mechanisms or unilateral liability exclusions may result in protracted litigation and unhedged balance sheet liabilities.

#### 4. Prescriptive Redlines & Mitigation Strategy
1. **Clause Structuring:** {mitigation}
2. **Procedural Safeguard:** Institute a mandatory 30-day written notice and cure period before declaring formal breach or terminating agreements.
3. **Remedy Alignment:** Ensure liability caps correlate reasonably with contract value (e.g. 12 months trailing fees).

---
> **Notice:** LexiGuard AI provides automated legal intelligence, pattern analysis, and informational research based on public legal doctrines. This does not constitute formal legal counsel or establish an attorney-client relationship. Consult licensed legal counsel in your specific jurisdiction for binding representation.
"""

        return {
            "query": query,
            "provider_used": "Local Semantic & Heuristic Engine" if not fallback_reason else f"Local Engine (Fallback from {self.provider})",
            "opinion": response_text,
            "domain": domain,
            "risk_assessment": risk_assessment,
            "citations": self._citations(retrieved_contexts)
        }

    @staticmethod
    def _citations(contexts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {"id": c.get("id"), "code_reference": c.get("code_reference"), "title": c.get("title")}
            for c in contexts
        ]

    def _call_gemini(self, query: str, retrieved_contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calls Google Gemini API via REST."""
        endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
        
        context_text = "\n".join([
            f"- {c['title']} ({c['code_reference']}): {c['summary']} Mitigation: {c['standard_mitigation']}"
            for c in retrieved_contexts
        ])

        payload = {
            "contents": [{
                "parts": [{
                    "text": f"You are LexiGuard AI, an elite legal advisor. Analyze this query with legal precision and cite references.\n\nRetrieved Legal Context:\n{context_text}\n\nUser Question:\n{query}"
                }]
            }]
        }

        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": self.gemini_key}
        )
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            generated_text = data["candidates"][0]["content"]["parts"][0]["text"]

        return {
            "query": query,
            "provider_used": "Google Gemini API (gemini-2.5-flash)",
            "opinion": generated_text,
            "domain": retrieved_contexts[0].get("domain") if retrieved_contexts else None,
            "citations": self._citations(retrieved_contexts)
        }

    def _call_openai(self, query: str, retrieved_contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calls OpenAI API via REST."""
        endpoint = "https://api.openai.com/v1/chat/completions"
        context_text = "\n".join([
            f"- {c['title']} ({c['code_reference']}): {c['summary']} Mitigation: {c['standard_mitigation']}"
            for c in retrieved_contexts
        ])
        
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "You are LexiGuard AI, an elite legal advisor. Provide detailed legal opinions, risk assessments, and redline suggestions."},
                {"role": "user", "content": f"Legal Authorities:\n{context_text}\n\nClient Question:\n{query}"}
            ]
        }

        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.openai_key}"
            }
        )
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            generated_text = data["choices"][0]["message"]["content"]

        return {
            "query": query,
            "provider_used": "OpenAI API (gpt-4o-mini)",
            "opinion": generated_text,
            "domain": retrieved_contexts[0].get("domain") if retrieved_contexts else None,
            "citations": self._citations(retrieved_contexts)
        }

    def _call_ollama(self, query: str, retrieved_contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calls local Ollama instance."""
        endpoint = f"{self.ollama_url}/api/generate"
        context_text = "\n".join(
            f"- {c['title']} ({c['code_reference']}): {c['summary']}" for c in retrieved_contexts
        )
        prompt = (
            "You are LexiGuard AI. Answer this legal query with citations, a risk assessment "
            f"and redline suggestions.\n\nRetrieved authorities:\n{context_text}\n\nQuestion: {query}\n"
        )
        payload = {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": False
        }
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            generated_text = data.get("response", "")

        return {
            "query": query,
            "provider_used": f"Ollama Local ({self.ollama_model})",
            "opinion": generated_text,
            "domain": retrieved_contexts[0].get("domain") if retrieved_contexts else None,
            "citations": self._citations(retrieved_contexts)
        }

# Singleton instance
llm_gateway = LLMGateway()
