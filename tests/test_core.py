"""Core-engine tests. These need no web framework and run offline."""
from pathlib import Path

import pytest

from app.config import settings
from app.core.contract_analyzer import contract_analyzer
from app.core.doc_generator import doc_generator
from app.core.llm_gateway import llm_gateway
from app.core.rag_engine import rag_engine

SAMPLES = settings.SAMPLES_DIR


def _analyze(name: str):
    return contract_analyzer.analyze_contract((SAMPLES / name).read_text(encoding="utf-8"))


def test_predatory_vendor_contract_is_high_risk():
    result = _analyze("high_risk_vendor_contract.txt")
    assert result["overall_risk_level"] == "HIGH RISK"
    assert result["overall_risk_score"] >= 70
    assert result["high_risk_count"] >= 5
    assert all(c["redline_proposal"] for c in result["clauses"] if c["risk_level"] == "HIGH")


def test_perpetual_nda_is_not_scored_low():
    # One bad clause must not be diluted away by boilerplate.
    result = _analyze("non_disclosure_agreement.txt")
    assert result["overall_risk_level"] == "MODERATE RISK"


def test_balanced_sla_is_low_risk():
    result = _analyze("software_license_sla.txt")
    assert result["overall_risk_level"] == "LOW RISK"
    assert result["high_risk_count"] == 0


def test_empty_contract_is_handled():
    result = contract_analyzer.analyze_contract("   \n  ")
    assert result["total_clauses"] == 0
    assert result["overall_risk_level"] == "UNKNOWN"


def test_rag_drops_irrelevant_matches():
    assert rag_engine.retrieve_relevant_contexts("weather on mars", top_k=3) == []


def test_rag_clamps_top_k():
    assert len(rag_engine.retrieve_relevant_contexts("non-compete liability indemnity gdpr", top_k=999)) <= 10


def test_offline_opinion_has_citations_and_no_emoji():
    ctx = rag_engine.retrieve_relevant_contexts("GDPR data breach notification", top_k=2)
    res = llm_gateway.generate_legal_opinion("GDPR data breach notification", ctx)
    assert res["citations"] and all(isinstance(c, dict) for c in res["citations"])
    assert "GDPR" in res["opinion"] or "Data" in res["opinion"]
    assert all(ord(ch) < 0x2600 or ch in "—–’“”§" for ch in res["opinion"])


def test_offline_opinion_without_authority_says_so():
    res = llm_gateway.generate_legal_opinion("weather on mars", [])
    assert "No statute in the library matched" in res["opinion"]


def test_every_template_renders_with_defaults():
    for tpl in doc_generator.list_templates():
        doc = doc_generator.generate_document(tpl["id"], {})
        assert "{{" not in doc["generated_text"], tpl["id"]
        assert len(doc["generated_text"]) > 200


def test_template_values_are_injected():
    doc = doc_generator.generate_document("tpl-nda", {"disclosing_party": "Acme Corp"})
    assert "Acme Corp" in doc["generated_text"]


def test_unknown_template_raises():
    with pytest.raises(ValueError):
        doc_generator.generate_document("nope", {})


def test_settings_defaults_load():
    assert settings.LLM_PROVIDER
    assert Path(settings.STATUTES_FILE).exists()
    assert Path(settings.TEMPLATES_FILE).exists()
