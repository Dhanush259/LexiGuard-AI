# Academic & Technical Project Report
## AI-Based Legal Advisory and Contract Intelligence System (LexiGuard AI)

---

### Executive Summary & Abstract
In modern commercial commerce, reviewing legal agreements, understanding statutory liabilities, and drafting customized contracts is labor-intensive, costly, and susceptible to human oversight. **LexiGuard AI** is an intelligent, automated legal decision-support system. It integrates **Retrieval-Augmented Generation (RAG)**, **vector similarity search**, and **computational clause risk heuristics** to deliver real-time legal advisory, automated contract risk scoring, and dynamic document generation. The system operates with zero external dependencies in local mode, ensuring strict confidentiality and enterprise compliance, with plug-and-play support for cloud LLMs (Google Gemini, OpenAI, Ollama).

---

### 1. Problem Statement
Small-to-medium enterprises (SMEs), freelancers, and corporate teams frequently encounter complex legal instruments without timely access to specialized legal counsel. Critical vulnerabilities—such as predatory indemnification clauses, one-sided liability caps, overbroad non-compete covenants, and uncurable termination terms—often pass unnoticed, resulting in severe financial loss and catastrophic litigation exposure.

Traditional solutions suffer from:
1. High cost and turnaround time of conventional legal retainers.
2. Privacy concerns when sending sensitive contractual drafts to third-party public cloud APIs.
3. Lack of structured statutory grounding, leading to LLM hallucinations when generic chatbots are queried for legal advice.

---

### 2. Project Objectives
1. **Develop a Grounded Legal RAG Pipeline:** Implement a vector retrieval mechanism indexing foundational commercial statutes, case law precedents, and standard mitigation guidelines.
2. **Build an Automated Contract Risk Analyzer:** Automatically decompose contracts into discrete clauses, assess 20+ danger predicates, calculate an aggregate 0–100% Risk Index, and formulate prescriptive counter-negotiation redlines.
3. **Provide an Interactive Drafting Wizard:** Support automated parameter-driven drafting of standard commercial agreements (NDAs, Consulting Agreements, Cease & Desist Notices, Privacy Policies).
4. **Ensure Strict Privacy & Local Operability:** Deliver a fully functional local heuristic synthesizer that executes without external API keys or cloud data transfers.
5. **Create an Intuitive Web Dashboard:** Deploy a modern, responsive Single Page Application (SPA) with real-time audit logging and analytics.

---

### 3. System Architecture & Methodology

#### 3.1 Retrieval-Augmented Generation (RAG)
LexiGuard employs a dual-stage RAG architecture:
1. **Indexing Stage:** A pre-curated legal corpus comprising Uniform Commercial Code (UCC) provisions, California Civil Code doctrines, GDPR/CCPA privacy standards, and Federal Trade Commission (FTC) non-compete rules is vectorized.
2. **Query Stage:** User queries undergo tokenization, stopword extraction, and TF-IDF vector projection:
   $$\text{TF}(t, d) = \frac{f_{t,d}}{\sum_{t'} f_{t',d}}$$
   $$\text{IDF}(t) = \log\left(\frac{N + 1}{\text{DF}(t) + 1}\right) + 1$$
   Top-ranked documents are selected via Cosine Similarity:
   $$\cos(\theta) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$$
3. **Synthesis:** The retrieved legal authorities are injected into the context window of the Multi-Provider LLM Gateway to generate a legally structured memorandum.

#### 3.2 Contract Risk Scoring Engine
The analyzer computes risk via weighted linear scoring:
- **High Risk:** Clauses containing predatory triggers (e.g. unconditional indemnity for third-party gross negligence, $< \$100$ liability cap with unlimited vendor liability, worldwide non-compete $> 12$ months) are weighted at $1.5\times$.
- **Moderate Risk:** Ambiguous terms lacking mutual reciprocity are weighted at $1.0\times$.
- **Low Risk:** Standard commercial boilerplates are weighted at $0.5\times$.

$$\text{Overall Risk Score} = \min\left(100, \frac{\sum_{i=1}^M w_i \cdot s_i}{\sum_{i=1}^M w_i}\right)$$

---

### 4. Experimental Results & Verification

#### Test Scenarios Evaluated:
1. **Predatory Vendor Supply Agreement:**
   - Input: Agreement containing $50 liability cap, 36-month worldwide non-compete, and Cayman Islands dispute forum.
   - Output: Risk Score **95% (HIGH RISK)**. All predatory clauses correctly isolated; substitute mutual liability and reasonable non-solicitation redlines provided.
2. **Perpetual Confidentiality Trap:**
   - Input: NDA lacking standard public-domain carve-outs and asserting perpetual confidentiality over general business data.
   - Output: Risk Score **60% (MODERATE RISK)**. Warning generated recommending a 2–3 year term with carve-outs for independently developed information.
3. **Balanced Enterprise Cloud SLA:**
   - Input: Industry-standard SaaS SLA with 12-month trailing fee liability cap, 99.9% uptime credit mechanism, and mutual GDPR data handling.
   - Output: Risk Score **28% (LOW RISK)**. Agreement passed with standard approval recommendation.

---

### 5. Technical Specifications
- **Backend Framework:** FastAPI, Pydantic Settings, Uvicorn
- **NLP / Information Retrieval:** Custom pure-Python TF-IDF vector search with L2-normalized cosine distance
- **Frontend Stack:** HTML5, hand-written CSS (light and dark, no CDN), Vanilla JavaScript (no build step, works offline)
- **Deployment Artifacts:** Docker, Docker Compose, Windows Batch (`run.bat`), POSIX Shell (`run.sh`)
- **Unit & Integration Tests:** Pytest test suite covering vector retrieval, clause segmentation, and REST endpoints.

---

### 6. Conclusion & Future Enhancements
LexiGuard AI demonstrates that legal document analysis and advisory can be automated with high precision, statutory grounding, and low latency without compromising data privacy. Future enhancements will explore fine-tuning specialized open-weights legal models (e.g., Legal-BERT, Mistral-Instruct-Legal) and integrating optical character recognition (OCR) for scanned physical agreements.
