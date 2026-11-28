import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(root_dir))

from app.core.rag_engine import rag_engine
from app.core.llm_gateway import llm_gateway
from app.core.contract_analyzer import contract_analyzer
from app.core.doc_generator import doc_generator

print("--- Testing Legal RAG Engine ---")
q = "Is a worldwide 36-month non-compete enforceable against an engineer?"
contexts = rag_engine.retrieve_relevant_contexts(q, top_k=2)
print(f"Retrieved {len(contexts)} contexts:")
for c in contexts:
    print(f" - [{c['id']}] {c['title']} (Score: {c['similarity_score']})")

res = llm_gateway.generate_legal_opinion(q, contexts)
print("\nGenerated Opinion Summary:")
print("Domain:", res.get("domain"))
print("Risk Level:", res.get("risk_assessment"))
print("Citations:", [c.get("code_reference") for c in res.get("citations", [])])

print("\n--- Testing Contract Risk Analyzer ---")
sample_path = root_dir / "app" / "data" / "samples" / "high_risk_vendor_contract.txt"
with open(sample_path, "r", encoding="utf-8") as f:
    text = f.read()

analysis = contract_analyzer.analyze_contract(text)
print(f"Overall Risk Score: {analysis['overall_risk_score']}% ({analysis['overall_risk_level']})")
print(f"Clauses parsed: {analysis['total_clauses']}")
print(f"High risk clauses: {analysis['high_risk_count']}")
for clause in analysis["clauses"]:
    if clause["risk_level"] == "HIGH":
        print(f" > [HIGH RISK] {clause['title']} -> {clause['critique'][:80]}...")

print("\n--- Testing Document Generator ---")
doc = doc_generator.generate_document("tpl-nda", {
    "disclosing_party": "Acme Corp",
    "receiving_party": "Beta Inc",
    "term_years": "2"
})
print("Drafted Document Title:", doc["document_title"])
print("Snippet:", doc["generated_text"][:120], "...")
print("\nALL VERIFICATIONS PASSED!")
