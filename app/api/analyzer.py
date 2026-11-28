from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.core.contract_analyzer import contract_analyzer
from app.config import settings
from app.api.audit import record_audit_event

router = APIRouter(prefix="/api/analyzer", tags=["Contract Risk Analyzer"])

class ContractAnalysisRequest(BaseModel):
    contract_text: str = Field(..., max_length=settings.MAX_CONTRACT_CHARS)
    document_name: Optional[str] = Field("Uploaded Contract", max_length=200)

class ClauseAnalysisModel(BaseModel):
    clause_id: str
    title: str
    category: str
    text: str
    risk_score: int
    risk_level: str
    danger_flags: List[str]
    critique: str
    recommendation: str
    redline_proposal: Optional[str] = None

class ContractAnalysisResponse(BaseModel):
    document_name: str
    overall_risk_score: int
    overall_risk_level: str
    summary: str
    total_clauses: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    clauses: List[ClauseAnalysisModel]

@router.post("/analyze-text", response_model=ContractAnalysisResponse)
def analyze_contract_text(request: ContractAnalysisRequest):
    """
    Parses contract text into clauses, evaluates risk factors,
    and returns comprehensive risk metrics with redline edits.
    """
    text = request.contract_text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Contract text is required.")

    analysis = contract_analyzer.analyze_contract(text)

    # Record audit event
    record_audit_event(
        event_type="CONTRACT_ANALYSIS",
        summary=f"Analyzed '{request.document_name}' - Score: {analysis['overall_risk_score']}% ({analysis['overall_risk_level']})",
        metadata={
            "document_name": request.document_name,
            "overall_score": analysis["overall_risk_score"],
            "risk_level": analysis["overall_risk_level"],
            "high_risk_clauses": analysis["high_risk_count"],
            "total_clauses": analysis["total_clauses"]
        }
    )

    return {
        "document_name": request.document_name or "Contract Document",
        **analysis
    }

@router.post("/upload")
async def upload_contract_file(file: UploadFile = File(...)):
    """Upload a contract file (.txt, .md, .json) for instant AI risk assessment."""
    try:
        content_bytes = await file.read(settings.MAX_UPLOAD_BYTES + 1)
        if len(content_bytes) > settings.MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="File is too large (2 MB maximum).")
        text = content_bytes.decode("utf-8", errors="replace")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    analysis = contract_analyzer.analyze_contract(text)

    record_audit_event(
        event_type="CONTRACT_UPLOAD_ANALYSIS",
        summary=f"Uploaded '{file.filename}' - Score: {analysis['overall_risk_score']}%",
        metadata={
            "filename": file.filename,
            "overall_score": analysis["overall_risk_score"]
        }
    )

    return {
        "document_name": file.filename,
        **analysis
    }

@router.get("/samples")
def get_sample_contracts():
    """Lists preloaded contract samples for demonstration and testing."""
    samples = [
        {
            "id": "high_risk_vendor",
            "name": "High-Risk Vendor Supply Agreement",
            "description": "Predatory agreement containing uncapped unilateral indemnity, $50 liability cap, 3-year non-compete, and offshore jurisdiction.",
            "filename": "high_risk_vendor_contract.txt"
        },
        {
            "id": "standard_nda",
            "name": "Mutual Non-Disclosure Agreement (Perpetual Trap)",
            "description": "Mutual NDA with an indefinite confidentiality term and no public-domain carve-out.",
            "filename": "non_disclosure_agreement.txt"
        },
        {
            "id": "cloud_sla",
            "name": "Enterprise Cloud Software License & SLA",
            "description": "Balanced enterprise SaaS agreement with mutual liability caps and ISO-compliant GDPR terms.",
            "filename": "software_license_sla.txt"
        }
    ]
    return samples

@router.get("/sample/{sample_id}")
def load_sample_contract_text(sample_id: str):
    """Retrieves full text of a preloaded sample contract."""
    mapping = {
        "high_risk_vendor": "high_risk_vendor_contract.txt",
        "standard_nda": "non_disclosure_agreement.txt",
        "cloud_sla": "software_license_sla.txt"
    }

    filename = mapping.get(sample_id)
    if not filename:
        raise HTTPException(status_code=404, detail="Sample not found.")

    filepath = settings.SAMPLES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Sample file missing from disk.")

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    return {
        "sample_id": sample_id,
        "filename": filename,
        "content": content
    }
