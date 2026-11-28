from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.core.rag_engine import rag_engine
from app.core.llm_gateway import llm_gateway
from app.api.audit import record_audit_event

router = APIRouter(prefix="/api/advisor", tags=["AI Legal Advisor"])

class LegalQueryRequest(BaseModel):
    query: str = Field(..., max_length=2000)
    top_k: Optional[int] = Field(3, ge=1, le=10)

class CitationModel(BaseModel):
    id: Optional[str] = None
    code_reference: Optional[str] = None
    title: Optional[str] = None

class LegalQueryResponse(BaseModel):
    query: str
    provider_used: str
    opinion: str
    domain: Optional[str] = None
    risk_assessment: Optional[str] = None
    citations: List[Any] = []
    contexts_retrieved: List[Dict[str, Any]] = []

@router.post("/query", response_model=LegalQueryResponse)
def get_legal_advice(request: LegalQueryRequest):
    """
    Submits a query to the AI Legal Advisory RAG engine.
    Retrieves statutory precedents and synthesizes an actionable legal memorandum.
    """
    q = request.query.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")

    # 1. Retrieve relevant statutory and doctrinal contexts
    contexts = rag_engine.retrieve_relevant_contexts(q, top_k=request.top_k)

    # 2. Synthesize structured legal opinion
    result = llm_gateway.generate_legal_opinion(q, contexts)

    # 3. Log audit event
    record_audit_event(
        event_type="LEGAL_QUERY",
        summary=f"Question: {q[:80]}{'…' if len(q) > 80 else ''}",
        metadata={
            "query": q,
            "provider": result.get("provider_used"),
            "domain": result.get("domain"),
            "risk_assessment": result.get("risk_assessment")
        }
    )

    return {
        "query": q,
        "provider_used": result.get("provider_used", "Local Engine"),
        "opinion": result.get("opinion", ""),
        "domain": result.get("domain"),
        "risk_assessment": result.get("risk_assessment"),
        "citations": result.get("citations", []),
        "contexts_retrieved": contexts
    }

@router.get("/samples")
def get_sample_queries():
    """Returns sample legal inquiries across major corporate and commercial domains."""
    return [
        {
            "category": "Employment & Labor",
            "query": "Is a 36-month worldwide non-compete clause enforceable against a software developer?"
        },
        {
            "category": "Contract Risk",
            "query": "Can a vendor limit their total aggregate liability to $50 while our liability remains uncapped?"
        },
        {
            "category": "Data Privacy & GDPR",
            "query": "What are our statutory notification deadlines and obligations if a customer data breach occurs?"
        },
        {
            "category": "Commercial Agreements",
            "query": "Can a client terminate our multi-year vendor agreement immediately without a 30-day cure period?"
        },
        {
            "category": "Intellectual Property",
            "query": "Does an independent contractor agreement automatically transfer pre-existing background code to the client?"
        }
    ]
