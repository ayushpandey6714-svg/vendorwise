<div align="center">

# 🧾 VendorWise

### **AI-Powered Quotation Auditor & Multi-Vendor Comparison System**

An end-to-end procurement auditing tool that extracts structured terms from vendor PDFs, verifies vendor math using deterministic Python `Decimal` arithmetic, checks buyer compliance constraints, and answers document questions with page-level source citations.

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-vendorwise.onrender.com-00D4A0?style=for-the-badge)](https://vendorwise.onrender.com)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repo-181717?style=for-the-badge&logo=github)](https://github.com/ayushpandey6714-svg/vendorwise)

<br/>

[![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Qdrant](https://img.shields.io/badge/Vector_DB-Qdrant-DC244C?style=flat)](https://qdrant.tech)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![Tests and Docker](https://github.com/ayushpandey6714-svg/vendorwise/actions/workflows/docker-check.yml/badge.svg)](https://github.com/ayushpandey6714-svg/vendorwise/actions/workflows/docker-check.yml)

</div>

---

## 🌟 Overview

Comparing multiple vendor PDF quotations manually is slow and error-prone—hidden fees, unclear tax bases, math mismatches, and warranty exclusions are easy to miss.

**VendorWise** automates the workflow cleanly:
1. **Multi-PDF Intake**: Upload up to **5 text-based PDF quotations** (INR) or run the built-in synthetic sample quotations.
2. **Structured Extraction**: Uses strict Pydantic schemas (`StrictModel`) so the LLM extracts prices, taxes, discounts, shipping, warranty, and delivery terms with exact source page snippets.
3. **Deterministic Math Audit**: Recomputes line-item subtotals, discounts, shipping, and taxes using Python `Decimal` (`ROUND_HALF_UP`) and flags discrepancies against the vendor's stated total.
4. **Compliance & What-If Simulator**: Evaluates RAM, storage, quantity, warranty, delivery deadline, and budget (`PASS` / `FAIL` / `UNKNOWN`) and lets buyers adjust constraints live to simulate savings.
5. **Cited Document Q&A**: Answers follow-up questions using Qdrant RAG retrieval and server-owned calculation tools, rejecting unverified citations.

---

## ⚡ Live Demo

👉 **[https://vendorwise.onrender.com](https://vendorwise.onrender.com)**

*(Hosted on Render Free Tier — the first visit after idle sleep takes ~30–50 seconds to wake up.)*

### Quick Demo Walkthrough
1. Keep **Use the 3 synthetic sample PDFs (Vendors A, B and C)** checked and click **Create analysis and extract** (~30–40s).
2. View **Vendor C** as the recommended winner (**₹1,190,000.00**) — Vendor A fails warranty (12 vs 36 months) and Vendor B fails delivery (12 vs 10 days).
3. Open **What-If Simulator**, change **Maximum delivery** from **10 to 14 days**, and apply to see **Vendor B** become eligible with **₹30,000 savings**.
4. Open **Document Q&A** and ask *"Does Vendor B include battery replacement?"* to see the cited page-2 evidence.
5. Download the audit-ready **Markdown report** from the Comparison tab.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    User([👤 User / Buyer]) <--> UI[🖥️ Streamlit Frontend - Dark Theme]
    UI <-->|REST API / JSON| API[⚡ FastAPI Backend Service]
    
    subgraph Data Processing Pipeline
        API --> PDF[📄 PDF Parser - pypdf]
        PDF --> Chunks[✂️ Page-Preserving Text Chunks]
        Chunks --> Embeddings[🔢 Embeddings: BGE Local / TF-IDF]
        Embeddings --> Qdrant[(🗄️ Qdrant Vector Store)]
    end

    subgraph Core Intelligence
        API --> LLM[🤖 LLM Engine: Gemini / OpenRouter / OpenAI]
        LLM <--> Tools[🛠️ Bounded Assistant Tools]
        Tools --> Qdrant
        Tools --> Engine[🧮 Decimal Audit Engine - logic.py]
    end

    Engine --> Results[📊 Comparison Matrix & PASS/FAIL Verdicts]
    Results --> UI
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| **AI & RAG** | Page-Preserving Chunking, Bounded Tool-Calling, Google Gemini / OpenRouter / OpenAI |
| **Vector Search** | **Qdrant** (local), **FastEmbed** (`BAAI/bge-small-en-v1.5`), **TF-IDF** (`scikit-learn` low-memory option) |
| **Backend** | **FastAPI**, **Uvicorn**, **Pydantic v2**, Python `Decimal`, `pypdf` |
| **Frontend** | **Streamlit** (Custom Dark Theme), `httpx` |
| **DevOps & CI** | **Docker**, **Render**, **GitHub Actions**, **Pytest**, **ty** |

---

## 🚀 Quick Start (Local)

### 1. Clone & install dependencies (Python 3.14)
```powershell
git clone https://github.com/ayushpandey6714-svg/vendorwise.git
cd vendorwise
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-lock.txt
```

### 2. Run in Fixture Mode (No API Key Needed)
**Terminal 1 — Backend:**
```powershell
$env:VENDORWISE_MODE = 'fixture'
$env:EMBEDDING_BACKEND = 'tfidf'
.\.venv\Scripts\python -m uvicorn vendorwise.api:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend:**
```powershell
.\.venv\Scripts\python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```
Open **[http://localhost:8501](http://localhost:8501)**. For live AI extraction on your own PDFs, copy `.env.example` to `.env`, set `VENDORWISE_MODE=live`, and add your `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, or `OPENAI_API_KEY`.

### 3. Or Run via Docker
```bash
docker compose up --build -d
```
Open **`http://localhost:7860`**.

---

## 📡 API Reference

Interactive Swagger docs run locally at `http://127.0.0.1:8000/docs`.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Runtime mode, embedding backend, and provider status |
| `POST` | `/analyses` | Create a new analysis session with buyer requirements |
| `POST` | `/analyses/{id}/documents` | Upload up to 5 PDF quotations (10 MiB, 20 pages max each) |
| `POST` | `/analyses/{id}/extract` | Run structured LLM (or fixture) extraction |
| `GET` | `/analyses/{id}/quotes` | Retrieve extracted quotation facts |
| `POST` | `/analyses/{id}/compare` | Run compliance checks and cost comparison |
| `POST` | `/analyses/{id}/what-if` | Simulate updated budget/warranty/delivery constraints |
| `POST` | `/analyses/{id}/ask` | Ask grounded questions with validated page citations |
| `GET` | `/analyses/{id}/report` | Download formatted Markdown audit report |

---

## 📂 Project Structure

```
vendorwise/
├── streamlit_app.py          # Dark-themed Streamlit frontend
├── vendorwise/               # FastAPI + RAG + audit package
│   ├── api.py                # REST endpoints & size-limit middleware
│   ├── schemas.py            # Strict Pydantic v2 contracts
│   ├── logic.py              # Deterministic Decimal audit & comparison
│   ├── assistant.py          # Bounded tool-calling Q&A agent
│   ├── retrieval.py          # Page-preserving chunking & Qdrant search
│   ├── pdf.py                # pypdf text extraction & provenance check
│   ├── provider.py           # Gemini / OpenRouter / OpenAI client + fallback
│   ├── service.py            # Orchestration & locking
│   ├── storage.py            # File-backed analysis repository
│   ├── usage.py              # SQLite rolling rate-limit budget
│   ├── config.py             # Environment configuration
│   └── report.py             # Markdown audit report generator
├── samples/                  # Synthetic sample PDFs (Vendors A, B, C)
├── tests/                    # API, logic, UI, limits, and mocked provider tests
├── Dockerfile                # Non-root single container (FastAPI + Streamlit)
└── render.yaml               # Render deployment blueprint
```

---

## 🛡️ Key Engineering Decisions

- **No Float Arithmetic**: All financial totals use Python `Decimal` (`ROUND_HALF_UP` to ₹0.01) so the LLM never computes prices.
- **Evidence Anchoring**: Extracted values require verbatim text snippets that mechanically exist on the cited PDF page (`validate_provenance`), and Q&A answers reject unretrieved citation IDs.
- **Bounded Tool Execution**: The assistant can only invoke `search_documents`, `calculate_quote_total`, and `compare_vendors` by server-owned `document_id`.
- **Untrusted Document Isolation**: PDF text is treated strictly as data (not instructions) to defend against prompt injection.

---

## 🧪 Running Tests

```powershell
.\.venv\Scripts\python -m pytest -v
```

---

## 👤 Author

**Ayush Pandey**
- GitHub: [@ayushpandey6714-svg](https://github.com/ayushpandey6714-svg)
- Project: [VendorWise](https://github.com/ayushpandey6714-svg/vendorwise)
