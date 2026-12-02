<div align="center">

# 🧾 VendorWise

### **AI-Powered Quotation Auditor & Multi-Vendor Comparison System**

VendorWise is a procurement assistant that audits vendor quotation PDFs, verifies commercial arithmetic with deterministic code, checks quotes against your requirements, and answers questions about the documents with page-level citations.

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-vendorwise.onrender.com-00D4A0?style=for-the-badge)](https://vendorwise.onrender.com)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repo-181717?style=for-the-badge&logo=github)](https://github.com/ayushpandey6714-svg/vendorwise)

<br/>

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Qdrant](https://img.shields.io/badge/Vector_DB-Qdrant-DC244C?style=flat)](https://qdrant.tech)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![Tests and Docker](https://github.com/ayushpandey6714-svg/vendorwise/actions/workflows/docker-check.yml/badge.svg)](https://github.com/ayushpandey6714-svg/vendorwise/actions/workflows/docker-check.yml)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Live Demo](#live-demo)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Testing & Evaluation](#testing--evaluation)
- [Reliability & Security](#reliability--security)
- [Limitations](#limitations)
- [Author](#author)

---

## Overview

Comparing several vendor PDF quotes by hand is slow and error-prone. Hidden charges, confusing tax bases, arithmetic mistakes, and warranty fine print often slip past human review.

**VendorWise** automates the workflow:
1. **Multi-PDF Intake**: Upload up to **5 text-based PDF quotations** (INR), or test immediately with the built-in synthetic sample PDFs (`samples/`).
2. **Structured Extraction**: Uses strict Pydantic v2 contracts (`StrictModel`) so extracted prices, taxes, discounts, shipping, warranty, and delivery terms carry exact source page numbers and verbatim excerpts.
3. **Deterministic Math Audit**: Recomputes line-item subtotals, discounts, shipping, and taxes using Python `Decimal` (`ROUND_HALF_UP` to ₹0.01) and flags discrepancies against the vendor's stated total. The LLM never does the math.
4. **Requirement Compliance & What-If Simulator**: Evaluates budget, quantity, RAM, storage, warranty, and delivery constraints (`PASS` / `FAIL` / `UNKNOWN`) and lets buyers adjust constraints live to see which vendor becomes eligible and how much it saves.
5. **Cited Document Q&A**: Answers follow-up questions using Qdrant retrieval and bounded server-owned tools, rejecting unverified citations.

---

## Live Demo

👉 **[https://vendorwise.onrender.com](https://vendorwise.onrender.com)**

*(Runs on Render's free tier — the first request after idle sleep takes ~30–60 seconds while the service wakes up.)*

### Quick Demo Walkthrough
1. Keep **Use the 3 synthetic sample PDFs (Vendors A, B and C)** selected and run extraction.
2. View **Vendor C** as the recommended winner (**₹1,190,000.00**) — Vendor A fails warranty (12 vs. 36 months) and Vendor B fails delivery (12 vs. 10 days).
3. Open **What-If Simulator**, change **Maximum delivery** from **10 to 14 days**, and apply to see **Vendor B** become eligible with **₹30,000 savings**.
4. Open **Document Q&A** and ask *"Does Vendor B include battery replacement?"* to inspect the cited page-2 evidence.
5. Download the audit-ready **Markdown report** from the Comparison tab.

---

## Key Features

| Capability | Detail |
|---|---|
| 📑 **Multi-PDF intake** | Up to 5 vendor PDFs per analysis (max 10 MiB and 20 pages each) |
| 🧮 **Deterministic math** | Stated vs. calculated totals verified with `Decimal` (`ROUND_HALF_UP` to ₹0.01), no floats |
| 🔍 **Hybrid RAG retrieval** | Local Qdrant vector search using `fastembed` (`BAAI/bge-small-en-v1.5`) or `tfidf` lexical vectors |
| 🤖 **Multi-LLM support** | Works with OpenRouter, Google Gemini, or OpenAI via OpenAI-compatible Chat Completions |
| 🛠️ **Bounded tool-calling** | Assistant is restricted to 3 server-controlled tools: `search_documents`, `calculate_quote_total`, `compare_vendors` |
| 📊 **Audit export** | Download a Markdown audit report with source evidence passages |
| 🌙 **Dark UI** | Custom dark-themed Streamlit frontend with clear `PASS` / `FAIL` / `UNKNOWN` status badges |

---

## How It Works

```mermaid
flowchart TD
    User([👤 User / Buyer]) <--> UI[🖥️ Streamlit Frontend]
    UI <-->|REST / JSON| API[⚡ FastAPI Backend]

    subgraph Data Processing Pipeline
        API --> PDF[📄 PDF Parser - pypdf]
        PDF --> Chunks[✂️ Page-Preserving Chunks]
        Chunks --> Embeddings[🔢 Embeddings: fastembed / tfidf]
        Embeddings --> Qdrant[(🗄️ Qdrant Vector Store)]
    end

    subgraph Core Intelligence
        API --> LLM[🤖 LLM: OpenRouter / Gemini / OpenAI]
        LLM <--> Tools[🛠️ Bounded Assistant Tools]
        Tools --> Qdrant
        Tools --> Engine[🧮 Decimal Audit Engine - logic.py]
    end

    Engine --> Results[📊 Comparison Matrix & PASS/FAIL Verdicts]
    Results --> UI
```

**Design principle:** The LLM reads documents (structured extraction and Q&A). All pricing, totals, and compliance verdicts are computed by deterministic backend code, and every extracted fact is anchored to a PDF page number and excerpt so a human can verify it.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **AI & RAG** | Page-preserving chunking, bounded tool-calling, OpenRouter / Google Gemini / OpenAI |
| **Embeddings & Vector DB** | **Qdrant** (local), **FastEmbed** (`BAAI/bge-small-en-v1.5`), **TF-IDF** (`scikit-learn`) |
| **Backend & Validation** | **FastAPI**, **Uvicorn**, **Pydantic v2**, Python `Decimal`, `pypdf` |
| **Frontend** | **Streamlit** (custom dark theme), `httpx` |
| **DevOps & Testing** | **Docker**, **Render**, **GitHub Actions**, **Pytest**, **ty** |

---

## Quick Start

### Option 1: Local Development

#### 1. Clone the repository
```bash
git clone https://github.com/ayushpandey6714-svg/vendorwise.git
cd vendorwise
```

#### 2. Create a virtual environment and install dependencies
<details open>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-lock.txt
```
</details>

<details>
<summary><b>Linux / macOS</b></summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
```
</details>

#### 3. Run in offline fixture mode (no API key needed)
Fixture mode uses deterministic fixture extraction and TF-IDF retrieval so everything runs offline.

<details open>
<summary><b>Windows (PowerShell)</b></summary>

Terminal 1 — Backend:
```powershell
$env:VENDORWISE_MODE = 'fixture'
$env:EMBEDDING_BACKEND = 'tfidf'
.\.venv\Scripts\python -m uvicorn vendorwise.api:app --host 127.0.0.1 --port 8000
```

Terminal 2 — Frontend:
```powershell
.\.venv\Scripts\python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```
</details>

<details>
<summary><b>Linux / macOS</b></summary>

Terminal 1 — Backend:
```bash
export VENDORWISE_MODE=fixture
export EMBEDDING_BACKEND=tfidf
.venv/bin/python -m uvicorn vendorwise.api:app --host 127.0.0.1 --port 8000
```

Terminal 2 — Frontend:
```bash
.venv/bin/python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```
</details>

Open **[http://localhost:8501](http://localhost:8501)** in your browser.

### Option 2: Docker
Runs backend and frontend together in a single container:
```bash
docker compose up --build -d
```
Open **[http://localhost:7860](http://localhost:7860)**.

---

## Configuration

Copy `.env.example` to `.env` and edit as needed:

```bash
cp .env.example .env
```

| Variable | Purpose | Default / Example |
|---|---|---|
| `VENDORWISE_MODE` | `fixture` (offline sample demo) or `live` (calls configured LLM) | `fixture` in `.env.example` (`live` in `config.py`) |
| `LLM_PROVIDER` | LLM backend: `openrouter`, `gemini`, or `openai` | `openrouter` in `.env.example` (`openai` in `config.py`) |
| `OPENROUTER_API_KEY` / `OPENROUTER_MODEL` | Credentials & model when `LLM_PROVIDER=openrouter` | `openrouter/free` |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | Credentials & model when `LLM_PROVIDER=gemini` | `gemini-3.5-flash-lite` |
| `OPENAI_API_KEY` / `OPENAI_MODEL` | Credentials & model when `LLM_PROVIDER=openai` | `gpt-4.1-mini` |
| `EMBEDDING_BACKEND` | `fastembed` (semantic embeddings) or `tfidf` (lightweight lexical baseline) | `fastembed` (`BAAI/bge-small-en-v1.5`) |
| `VENDORWISE_AI_REQUESTS_PER_MINUTE` / `_PER_DAY` | Rolling rate-limit budget for live AI requests | `20` / `100` |
| `VENDORWISE_PUBLIC_DEMO` | Locks public deployments to `fixture` mode and built-in samples | `false` |

### Using a Real LLM on Custom PDFs
1. Set `VENDORWISE_MODE=live` and `VENDORWISE_PUBLIC_DEMO=false` in `.env`.
2. Choose `LLM_PROVIDER` (`openrouter`, `gemini`, or `openai`) and set the matching `*_API_KEY`.
3. Start the backend and frontend without overriding `VENDORWISE_MODE` to `fixture`.

---

## API Reference

Interactive Swagger docs are available at `http://127.0.0.1:8000/docs` when the backend is running.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Runtime mode, embedding backend, and provider status |
| `POST` | `/analyses` | Create a new isolated analysis session with buyer requirements |
| `POST` | `/analyses/{id}/documents` | Upload up to 5 PDF quotations (`multipart/form-data`, 10 MiB / 20 pages max each) |
| `POST` | `/analyses/{id}/extract` | Run structured extraction (live LLM or fixture) |
| `GET` | `/analyses/{id}/quotes` | Retrieve extracted pricing, spec facts, and provenance |
| `POST` | `/analyses/{id}/compare` | Run deterministic compliance checks and cost comparison |
| `POST` | `/analyses/{id}/what-if` | Simulate updated budget, warranty, or delivery constraints |
| `POST` | `/analyses/{id}/ask` | Ask grounded questions with validated page citations |
| `GET` | `/analyses/{id}/report` | Download formatted Markdown audit report |

---

## Project Structure

```text
vendorwise/
├── streamlit_app.py          # Dark-themed Streamlit frontend
├── vendorwise/               # Core FastAPI + RAG + audit package
│   ├── api.py                # REST endpoints & size-limit middleware
│   ├── schemas.py            # Strict Pydantic v2 contracts
│   ├── logic.py              # Deterministic Decimal math & audit engine
│   ├── assistant.py          # Bounded AI agent with tool execution
│   ├── retrieval.py          # Page-preserving chunking & Qdrant RAG
│   ├── pdf.py                # pypdf text extraction & provenance check
│   ├── provider.py           # Unified OpenAI / Gemini / OpenRouter client
│   ├── service.py            # Workflow orchestration & locking
│   ├── storage.py            # File-backed analysis repository
│   ├── usage.py              # SQLite rolling rate-limit budget
│   ├── errors.py             # Domain & HTTP error types
│   ├── config.py             # Typed environment configuration
│   └── report.py             # Markdown audit report generator
├── samples/                  # Synthetic sample quotations (Vendors A, B, C)
├── tests/                    # Automated unit, API, retrieval, tool, and UI tests
├── evaluation/               # Dev/held-out synthetic splits, runner, and saved results
├── scripts/                  # Container supervisor, sample generator, and smoke tests
├── Dockerfile                # Non-root single-container image (FastAPI + Streamlit)
├── compose.yaml              # Local Docker Compose setup
├── render.yaml               # Render deployment blueprint
└── requirements-lock.txt     # Pinned dependencies
```

---

## Testing & Evaluation

- **Automated tests**: The `tests/` suite (79 tests) covers `Decimal` audit logic, upload limits, session isolation, provenance checks, retrieval, bounded tool-calling, UI flows, and mocked provider contracts:
  ```bash
  python -m pytest -v
  ```
- **Evaluation harness**: `evaluation/` includes `dev.json` (20 synthetic cases) and `heldout.json` (6 synthetic cases) with saved fixture runs in `evaluation/results/` (e.g., `6/6` cases passed in `heldout-fixture-fastembed.json` to verify calculation, compliance, recommendation, and retrieval plumbing; live LLM extraction accuracy is not automatically benchmarked without live credentials).

---

## Reliability & Security

- **No Float Arithmetic**: All currency values use Python `Decimal` (`ROUND_HALF_UP` to ₹0.01) so the LLM never performs pricing math.
- **Evidence Anchoring**: Extracted facts require a valid PDF page number and verbatim text excerpt (`validate_provenance`), and Q&A answers reject unretrieved citation IDs.
- **Bounded Tool Execution**: The Q&A assistant can only call 3 server-controlled tools (`search_documents`, `calculate_quote_total`, `compare_vendors`) scoped by server-owned `document_id`.
- **Untrusted Document Isolation**: PDF text is treated strictly as untrusted data, not instructions, mitigating prompt injection from vendor documents.

---

## Limitations

- **Text-based PDFs only**: Scanned or image-only PDFs are not supported (no OCR).
- **Size limits**: Up to 5 files per analysis, 10 MiB and 20 pages per file.
- **LLM extraction accuracy**: Arithmetic is deterministic, but extracted field values in live mode depend on the configured LLM — always inspect the cited excerpt for critical decisions.
- **Fixed requirement set**: Compliance checks currently cover budget, quantity, RAM, storage, warranty, and delivery time.
- **Currency**: Amounts are handled in INR (₹).
- **Demo hosting**: The public Render free-tier demo may take ~30–60s to wake from sleep.

---

## Author

**Ayush Pandey**
- GitHub: [@ayushpandey6714-svg](https://github.com/ayushpandey6714-svg)
- Project: [VendorWise](https://github.com/ayushpandey6714-svg/vendorwise)
