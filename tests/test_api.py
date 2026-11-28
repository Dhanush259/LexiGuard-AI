from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"

def test_advisor_query_endpoint():
    response = client.post("/api/advisor/query", json={
        "query": "Is a worldwide 3-year non-compete enforceable?",
        "top_k": 2
    })
    assert response.status_code == 200
    data = response.json()
    assert "opinion" in data
    assert len(data["opinion"]) > 50
    assert len(data["contexts_retrieved"]) > 0

def test_analyzer_endpoint():
    contract_sample = """
    1. TERMINATION
    Client may terminate without notice.
    
    2. INDEMNITY
    Vendor indemnifies Client for any and all losses.
    """
    response = client.post("/api/analyzer/analyze-text", json={
        "contract_text": contract_sample,
        "document_name": "Test Agreement"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["total_clauses"] >= 2
    assert "overall_risk_score" in data

def test_drafter_templates_endpoint():
    response = client.get("/api/drafter/templates")
    assert response.status_code == 200
    templates = response.json()
    assert len(templates) >= 3

def test_statutes_endpoint():
    response = client.get("/api/statutes/")
    assert response.status_code == 200
    data = response.json()
    assert data["total_results"] >= 5


def test_empty_query_is_rejected():
    assert client.post("/api/advisor/query", json={"query": "  "}).status_code == 400


def test_overlong_query_is_rejected():
    assert client.post("/api/advisor/query", json={"query": "x" * 2001}).status_code == 422


def test_empty_contract_is_rejected():
    assert client.post("/api/analyzer/analyze-text", json={"contract_text": " "}).status_code == 400


def test_sample_contracts_load():
    for sample in ("high_risk_vendor", "standard_nda", "cloud_sla"):
        res = client.get(f"/api/analyzer/sample/{sample}")
        assert res.status_code == 200 and len(res.json()["content"]) > 100
    assert client.get("/api/analyzer/sample/unknown").status_code == 404


def test_document_generation_and_unknown_template():
    ok = client.post("/api/drafter/generate", json={"template_id": "tpl-nda", "field_values": {}})
    assert ok.status_code == 200 and "{{" not in ok.json()["generated_text"]
    bad = client.post("/api/drafter/generate", json={"template_id": "nope", "field_values": {}})
    assert bad.status_code == 400


def test_statute_filters_and_lookup():
    assert client.get("/api/statutes/", params={"search": "gdpr"}).json()["total_results"] >= 1
    assert client.get("/api/statutes/", params={"search": "zzzzqq"}).json()["total_results"] == 0
    assert client.get("/api/statutes/domains").json()["domains"]
    assert client.get("/api/statutes/STAT-001").status_code == 200
    assert client.get("/api/statutes/NOPE").status_code == 404


def test_audit_trail_records_and_clears():
    client.post("/api/audit/clear")
    client.post("/api/advisor/query", json={"query": "Is a non-compete enforceable?"})
    stats = client.get("/api/audit/stats").json()
    assert stats["total_queries_served"] == 1
    ids = [e["id"] for e in client.get("/api/audit/logs").json()["events"]]
    assert len(ids) == len(set(ids))
    client.post("/api/audit/clear")
    assert client.get("/api/audit/stats").json()["total_queries_served"] == 0


def test_index_page_is_served():
    res = client.get("/")
    assert res.status_code == 200 and "LexiGuard" in res.text
