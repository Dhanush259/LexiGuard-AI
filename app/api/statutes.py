from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from app.core.rag_engine import rag_engine

router = APIRouter(prefix="/api/statutes", tags=["Statutes & Legal Precedents"])

@router.get("/")
def list_statutes(
    domain: Optional[str] = Query(None, description="Filter by legal domain"),
    search: Optional[str] = Query(None, description="Search keyword in title or summary")
):
    """Retrieves all indexed statutory authorities, with optional domain filter and search."""
    statutes = rag_engine.statutes

    if domain:
        statutes = [s for s in statutes if domain.lower() in s.get("domain", "").lower()]

    if search:
        s_lower = search.lower()
        statutes = [
            s for s in statutes
            if s_lower in s.get("title", "").lower()
            or s_lower in s.get("summary", "").lower()
            or s_lower in s.get("code_reference", "").lower()
            or any(s_lower in kw.lower() for kw in s.get("keywords", []))
        ]

    return {
        "total_results": len(statutes),
        "statutes": statutes
    }

@router.get("/domains")
def get_statute_domains():
    """Lists distinct legal domains in the knowledge base."""
    domains = sorted(list({s.get("domain") for s in rag_engine.statutes if s.get("domain")}))
    return {"domains": domains}

@router.get("/{statute_id}")
def get_statute_by_id(statute_id: str):
    """Fetches full statute record by its unique identifier."""
    for s in rag_engine.statutes:
        if s.get("id", "").lower() == statute_id.lower():
            return s
    raise HTTPException(status_code=404, detail="Statute reference not found.")
