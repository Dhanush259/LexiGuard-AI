from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.core.doc_generator import doc_generator
from app.api.audit import record_audit_event

router = APIRouter(prefix="/api/drafter", tags=["Legal Document Drafter"])

class GenerateDocumentRequest(BaseModel):
    template_id: str
    field_values: Dict[str, Any]

class GeneratedDocumentResponse(BaseModel):
    template_id: str
    document_title: str
    category: str
    generated_text: str
    parameters_used: Dict[str, Any]

@router.get("/templates")
def list_available_templates():
    """Lists all legal drafting templates and their configurable fields."""
    return doc_generator.list_templates()

@router.get("/template/{template_id}")
def get_template_details(template_id: str):
    """Retrieves full template schema and default values."""
    tpl = doc_generator.get_template(template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found.")
    return tpl

@router.post("/generate", response_model=GeneratedDocumentResponse)
def generate_legal_document(request: GenerateDocumentRequest):
    """
    Renders a legally compliant agreement or notice using the chosen template
    and customized parameters.
    """
    try:
        doc = doc_generator.generate_document(request.template_id, request.field_values)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    record_audit_event(
        event_type="DOCUMENT_DRAFTED",
        summary=f"Generated '{doc['document_title']}'",
        metadata={
            "template_id": request.template_id,
            "title": doc["document_title"],
            "category": doc["category"]
        }
    )

    return doc
