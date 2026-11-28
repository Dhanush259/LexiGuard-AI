# LexiGuard AI — Architectural Overview

This document describes the high-level architecture, module decomposition, and data flow of the LexiGuard AI Legal Advisory System.

---

## 🏛️ System Architecture Diagram

```
+-----------------------------------------------------------------------------------+
|                                Client Layer                                       |
|  Vanilla JS single-page UI • Hash router • REST Fetch API            |
+-----------------------------------------+-----------------------------------------+
                                          | HTTP / JSON
                                          v
+-----------------------------------------------------------------------------------+
|                                FastAPI REST Gateway                               |
|  /api/advisor  •  /api/analyzer  •  /api/drafter  •  /api/statutes  •  /api/audit  |
+--------------------+--------------------+--------------------+--------------------+
                     |                    |                    |
                     v                    v                    v
         +--------------------+  +--------------------+  +--------------------+
         |   RAG Engine       |  | Contract Analyzer  |  | Document Drafter   |
         | (Vector Retrieval) |  | (Clause Evaluator) |  | (Template Engine)  |
         +---------+----------+  +---------+----------+  +---------+----------+
                   |                       |                       |
                   |                       |                       |
+------------------v-----------------------v-----------------------v----------------+
|                             Core Intelligence Modules                             |
|  - SimpleVectorSearch (TF-IDF + Cosine Similarity)                                |
|  - Heuristic Danger Signals & Predicate Pattern Matcher                           |
|  - LLM Gateway (Local Synthesizer / Google Gemini / OpenAI / Ollama)              |
+------------------------------------------+----------------------------------------+
                                           |
                                           v
+-----------------------------------------------------------------------------------+
|                                  Data Layer                                       |
|  - legal_statutes.json (Pre-indexed statutory corpus & case doctrines)            |
|  - templates.json (Standard legal drafting instruments)                           |
|  - samples/ (High-risk vendor agreement, NDAs, SaaS SLAs)                         |
|  - In-memory Compliance Audit Trail                                               |
+-----------------------------------------------------------------------------------+
```

---

## 🔄 Data Flow: Retrieval-Augmented Generation (RAG)

1. **Query Ingestion:** User inputs a natural language legal inquiry (e.g., *"Is a 36-month worldwide non-compete enforceable?"*).
2. **Tokenization & Stopword Filtering:** Pure-Python tokenizer extracts domain-specific n-grams and alphanumeric tokens.
3. **TF-IDF Vector Projection:** The query is projected into the statutory vector space using inverted document frequency weights:
   $$w_{t,d} = \text{TF}(t, d) \times \log\left(\frac{N + 1}{\text{DF}(t) + 1}\right)$$
4. **Cosine Similarity Ranking:** Dot product of L2-normalized query and document vectors is computed:
   $$\text{Sim}(Q, D_i) = \frac{\vec{Q} \cdot \vec{D_i}}{\|\vec{Q}\| \|\vec{D_i}\|}$$
5. **Context Augmentation:** Top-$K$ statutory authorities, code references, and standard mitigation rules are injected into the prompt.
6. **Synthesis:** The LLM Gateway (local or external) formats an executive legal memorandum with citations and risk assessment.

---

## 🛡️ Contract Risk Scoring Algorithm

The `ContractAnalyzer` assesses agreements through a multi-stage pipeline:

1. **Clause Segmentation:** Regular expressions parse numbered headers, titles, and section markers.
2. **Category Classification:** Keyword density maps each clause to categories (Indemnification, Limitation of Liability, Non-Compete, Termination, IP, etc.).
3. **Danger Predicate Evaluation:** Specific legal triggers are evaluated (e.g. unilateral indemnities, liability caps under $100 with uncapped counterparty liability, worldwide non-competes).
4. **Severity Weighting:**
   - **High Risk:** Weight 1.5x
   - **Moderate Risk:** Weight 1.0x
   - **Low Risk:** Weight 0.5x
5. **Normalized Risk Index:**
   $$\text{Score} = \min\left(100, \frac{\sum w_i \cdot s_i}{\sum w_i}\right)$$
   Where $s_i$ is individual clause severity (0-100).
6. **Redline Generation:** Standard balanced substitute clauses are dynamically synthesized for counter-proposals.
