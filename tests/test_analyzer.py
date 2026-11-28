import pytest
from app.core.contract_analyzer import ContractAnalyzer

def test_contract_analyzer_segmentation():
    analyzer = ContractAnalyzer()
    sample = """
    1. INDEMNITY
    Vendor shall indemnify and hold harmless Client from all losses.
    
    2. LIMITATION OF LIABILITY
    Client's liability is capped at $50.
    """
    clauses = analyzer.segment_clauses(sample)
    assert len(clauses) >= 2

def test_contract_analyzer_high_risk_detection():
    analyzer = ContractAnalyzer()
    predatory_clause = "Vendor shall unconditionally indemnify Client from any and all damages regardless of negligence."
    res = analyzer.evaluate_clause_risk("INDEMNIFICATION", predatory_clause)
    assert res["risk_level"] == "HIGH"
    assert res["risk_score"] >= 80
    assert len(res["danger_flags"]) > 0
    assert res["redline_proposal"] is not None

def test_full_contract_risk_assessment():
    analyzer = ContractAnalyzer()
    text = """
    1. INDEMNITY
    Vendor indemnifies Client for all losses.
    
    2. NON-COMPETE
    Vendor shall not work anywhere in the world for 36 months following termination.
    """
    analysis = analyzer.analyze_contract(text)
    assert analysis["total_clauses"] >= 2
    assert analysis["high_risk_count"] >= 1
    assert analysis["overall_risk_score"] >= 60
