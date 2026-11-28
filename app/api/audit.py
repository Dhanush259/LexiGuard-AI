import itertools
import threading
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Query

from app.config import settings
from app.core.doc_generator import doc_generator
from app.core.rag_engine import rag_engine

router = APIRouter(prefix="/api/audit", tags=["Compliance & Audit Logs"])

MAX_EVENTS = 200
_lock = threading.Lock()
_counter = itertools.count(1001)
AUDIT_LOGS: List[Dict[str, Any]] = []


def _make_event(event_type: str, summary: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {
        "id": f"AUD-{next(_counter)}",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "event_type": event_type,
        "summary": summary,
        "metadata": metadata or {},
    }


def record_audit_event(event_type: str, summary: str, metadata: Optional[Dict[str, Any]] = None) -> None:
    """Record an audit trail entry (newest first, capped at MAX_EVENTS)."""
    with _lock:
        AUDIT_LOGS.insert(0, _make_event(event_type, summary, metadata))
        del AUDIT_LOGS[MAX_EVENTS:]


record_audit_event(
    "SYSTEM_STARTUP",
    "Knowledge base and drafting templates loaded.",
    {"version": settings.APP_VERSION, "status": "ONLINE"},
)


@router.get("/logs")
def get_audit_logs(limit: int = Query(50, ge=1, le=MAX_EVENTS)):
    """Returns audit events, newest first."""
    with _lock:
        return {"total_events": len(AUDIT_LOGS), "events": AUDIT_LOGS[:limit]}


@router.get("/stats")
def get_system_stats():
    """Returns usage analytics and risk metrics."""
    with _lock:
        events = list(AUDIT_LOGS)

    queries = sum(1 for e in events if e["event_type"] == "LEGAL_QUERY")
    contracts = [e for e in events if e["event_type"].startswith("CONTRACT")]
    drafted = sum(1 for e in events if e["event_type"] == "DOCUMENT_DRAFTED")
    scores = [e["metadata"]["overall_score"] for e in contracts if "overall_score" in e["metadata"]]

    return {
        "total_queries_served": queries,
        "contracts_analyzed": len(contracts),
        "documents_generated": drafted,
        "average_contract_risk_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "active_statutes_indexed": len(rag_engine.statutes),
        "supported_templates": len(doc_generator.templates),
        "system_status": "OPERATIONAL",
    }


@router.post("/clear")
def clear_audit_logs():
    """Resets the audit trail."""
    with _lock:
        AUDIT_LOGS.clear()
        AUDIT_LOGS.append(_make_event("AUDIT_CLEARED", "Audit trail reset.", {}))
    return {"message": "Audit logs cleared successfully."}
