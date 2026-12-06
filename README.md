# 🧾 VendorWise

**AI reads the PDFs. Python does the math.**
Compare up to 5 vendor laptop quotations (in INR) with exact arithmetic audits, requirement checks and cited document Q&A.

[![Live Demo](https://img.shields.io/badge/Live_Demo-vendorwise.onrender.com-00D4A0?style=for-the-badge)](https://vendorwise.onrender.com)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=flat)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=flat)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

<p align="center">
  <img src="docs/01-overview.png" alt="VendorWise overview" width="420">
</p>

> ⏳ **Note:** the live demo runs on Render's free tier, so the first load can take **30–60 seconds** while the server wakes up.
> You can try it without uploading anything by using the built-in sample quotes.

---

## 🎯 The Problem

Procurement teams often compare several vendor quotes as PDFs. Checking them by hand is slow, and mistakes slip through: totals that don't add up, tax handled differently by each vendor, and warranty conditions buried on page 2.

## ✅ What VendorWise Does

1. **Multi-PDF intake.** Upload up to 5 quotation PDFs (max 10 MiB and 20 pages each), or load the built-in synthetic sample quotes.
2. **Structured extraction with evidence.** An LLM extracts fields (manufacturer, model, quantity, RAM, storage, unit price, discount, tax, warranty, delivery) into a strict Pydantic v2 schema. Every field keeps its source file, page number and the exact passage it came from. A missing field is marked as missing, never treated as zero.
3. **Exact arithmetic audit.** Stated totals are compared with totals recomputed from line items using Python's `Decimal` (`ROUND_HALF_UP`, tolerance INR 0.01). No LLM is involved in any price or total calculation.
4. **Requirement checks.** Quantity, RAM, storage, warranty, delivery and budget are each given a `PASS`, `FAIL` or `UNKNOWN` verdict with evidence. The recommended winner is the lowest verified total among offers that pass every mandatory requirement.
5. **What-if simulator.** Change the budget or delivery deadline and see which vendor becomes the best option. This runs without an LLM.
6. **Cited document Q&A (RAG).** Ask questions such as *"Is battery replacement covered under warranty?"* and get answers tied to page-level citations. Citations that were not actually retrieved are automatically rejected.
7. **Audit report export.** Download a Markdown report that includes the source passages.

---

## 📸 A Walkthrough (sample run on the built-in synthetic quotes)

### 1. Comparison: compliance matrix and cost audit

<img src="docs/02-comparison.png" alt="Comparison tab with compliance matrix and cost chart" width="520">

Each vendor is checked against every requirement. Here Vendor A fails on warranty, Vendor B fails on delivery, and Vendor C is the only eligible offer.

### 2. Extracted data and evidence

<img src="docs/03-extracted-evidence.png" alt="Extracted fields with source evidence" width="520">

Every extracted field can be inspected and traced back to a page and passage in the PDF.

### 3. Deterministic audit

<img src="docs/04-deterministic-audit.png" alt="Deterministic calculation breakdown" width="520">

The final total is rebuilt step by step in Python and compared with the total stated in the quote:

```
20 × INR 50,000        = INR 1,000,000.00
Discount deducted      = INR 0.00
Shipping added         = INR 10,000.00
Tax (on discounted subtotal) = INR 180,000.00
Calculated final total = INR 1,190,000.00  ✔ matches stated total
```

Charges that are already included in the unit price are not added again.

### 4. Cited document Q&A

<img src="docs/05-cited-qa.png" alt="Cited question answering over quotations" width="520">

When the documents don't support the question's premise (here, a 4-month warranty), the answer says so and cites the real warranty terms instead of guessing.

---

## 🏛️ How It Works

```mermaid
flowchart TD
    User([User]) <--> UI[Streamlit frontend]
    UI <-->|REST / JSON| API[FastAPI backend]

    subgraph Ingestion
        API --> PDF[PDF parser: pypdf]
        PDF --> Chunks[Page-preserving chunks]
        Chunks --> Emb[Embeddings: TF-IDF or BGE]
        Emb --> Qdrant[(Qdrant vector store)]
    end

    subgraph Reasoning
        API --> LLM[LLM: Gemini / OpenRouter / OpenAI]
        LLM <--> Tools[3 bounded tools]
        Tools --> Qdrant
        Tools --> Engine[Decimal audit engine: logic.py]
    end

    Engine --> Results[Comparison matrix and PASS / FAIL / UNKNOWN verdicts]
    Results --> UI
```

**Where the LLM is used, and where it isn't**

| Step | Done by |
| --- | --- |
| Extracting quote fields (prices, specs, warranty) from PDF text | LLM (or fixtures in demo mode) |
| Adding up line items, tax and totals | Deterministic Python (`Decimal`) |
| Checking requirements and producing PASS / FAIL / UNKNOWN | Deterministic Python |
| What-if simulation | Deterministic Python |
| Answering free-form questions | LLM, limited to retrieved passages and 3 tools |

---

## 🧠 Design Decisions

- **Decimal, not float, for money.** Floats drift, so every currency value uses `Decimal` with explicit rounding.
- **The LLM never does the maths.** The assistant can only call 3 server-controlled tools: `search_documents`, `calculate_quote_total` and `compare_vendors`. It cannot invent or change a price.
- **Every fact needs evidence.** Extracted quote facts must carry a page number and an exact excerpt, so a reviewer can verify them. "Missing" is a state of its own and is never silently treated as zero.
- **Citations are validated.** The answer's citations are checked against the passages that were actually retrieved, and unretrieved ones are rejected.
- **PDFs are untrusted input.** Text inside a PDF is treated as data, so instructions hidden in a quote cannot change the comparison criteria.
- **Page-preserving chunks.** Chunks keep their page number, which is what makes page-level citations possible.
- **Two retrieval modes.** TF-IDF is a lightweight lexical option that needs no model download (used in demo mode). BGE (`BAAI/bge-small-en-v1.5`, via FastEmbed) gives semantic search.
- **Provider-agnostic LLM layer.** One client in `provider.py` works with Gemini, OpenRouter or OpenAI through the Chat Completions format.

---

## ⚠️ Limitations

- LLM-based extraction can still make mistakes. The audit is only as good as the extracted fields, which is why every field carries its source page and passage for you to check.
- Built for laptop quotations priced in INR. Other product types and currencies are not covered.
- Text-based PDFs only. There is no OCR, so scanned quotes will not work.
- Limits: 5 PDFs per analysis, 10 MiB and 20 pages per file.
- The built-in requirement checks cover quantity, RAM, storage, warranty, delivery and budget. Other requirements are not checked automatically.
- The demo runs on a free tier and may be slow on first load.

---

## 📊 Evaluation

<!-- Fill these from your evaluation/ folder. Use real numbers only. Delete any row you have not measured. -->

Evaluated on **[N] quotations** from the held-out set in [`evaluation/`](evaluation/).

| What was measured | Result |
| --- | --- |
| Total extracted correctly | [X / N] |
| Specs (RAM, storage, warranty) extracted correctly | [X / N] |
| Retrieval hit rate (correct page in top-k) | [X %] at k = [k] |
| Compliance verdict matches manual check | [X / N] |

Method: [one or two lines on how you measured, e.g. compared against manually labelled answers].

---

## 🛠️ Tech Stack

| Layer | Technologies |
| --- | --- |
| AI / RAG | Page-preserving chunking, tool-calling assistant, Gemini / OpenRouter / OpenAI |
| Embeddings & vector DB | Qdrant, FastEmbed (`BAAI/bge-small-en-v1.5`), TF-IDF (`scikit-learn`) |
| Backend | FastAPI, Uvicorn, Pydantic v2, `pypdf`, Python `Decimal` |
| Frontend | Streamlit, `httpx` |
| DevOps & testing | Docker, Render, GitHub Actions CI, Pytest (64 tests) |

---

## 🚀 Quick Start

### Option 1: Run locally in demo mode (no API keys needed)

```bash
git clone https://github.com/ayushpandey6714-svg/vendorwise.git
cd vendorwise
python -m venv .venv
```

Install dependencies:

```powershell
# Windows
.\.venv\Scripts\python -m pip install -r requirements-lock.txt
```

```bash
# macOS / Linux
.venv/bin/python -m pip install -r requirements-lock.txt
```

**Terminal 1: backend (Windows PowerShell)**

```powershell
$env:VENDORWISE_MODE = 'fixture'
$env:EMBEDDING_BACKEND = 'tfidf'
.\.venv\Scripts\python -m uvicorn vendorwise.api:app --host 127.0.0.1 --port 8000
```

**Terminal 2: frontend**

```powershell
.\.venv\Scripts\python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

Open <http://localhost:8501>.

### Option 2: Use a real LLM

Copy `.env.example` to `.env`, add your provider key (Gemini, OpenRouter or OpenAI) and start the backend without `VENDORWISE_MODE=fixture`.

### Option 3: Docker

```bash
docker compose up --build -d
```

Open <http://localhost:7860>.

---

## 📡 API Reference

The Streamlit app is only the user interface. All the real work happens in a separate **FastAPI backend**, and the UI talks to it through these endpoints. You can also call them directly (with `curl`, Postman or your own frontend) without the UI.

Interactive Swagger docs are available at <http://127.0.0.1:8000/docs> when running locally.

<details>
<summary><b>Show all endpoints</b></summary>

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Runtime status, provider setup and embedding mode |
| `POST` | `/analyses` | Create a new isolated analysis session |
| `POST` | `/analyses/{id}/documents` | Upload up to 5 PDF quotes |
| `POST` | `/analyses/{id}/extract` | Extract structured quote data |
| `GET` | `/analyses/{id}/quotes` | Get extracted prices and specs |
| `POST` | `/analyses/{id}/compare` | Run the arithmetic audit and requirement checks |
| `POST` | `/analyses/{id}/what-if` | Re-run with changed constraints |
| `POST` | `/analyses/{id}/ask` | Ask a question with validated citations |
| `GET` | `/analyses/{id}/report` | Download the Markdown audit report |

</details>

---

## 📂 Project Structure

```
vendorwise/
├── streamlit_app.py     # Streamlit UI
├── vendorwise/          # Core package
│   ├── api.py           # FastAPI routes and middleware
│   ├── schemas.py       # Pydantic data models
│   ├── logic.py         # Decimal arithmetic and audit logic
│   ├── assistant.py     # Bounded tool-calling assistant
│   ├── retrieval.py     # Chunking, indexing and Qdrant search
│   ├── pdf.py           # PDF text extraction
│   ├── provider.py      # Gemini / OpenAI / OpenRouter client
│   ├── service.py       # Workflow orchestration
│   ├── storage.py       # Session and analysis storage
│   ├── config.py        # Typed environment configuration
│   └── report.py        # Markdown report builder
├── docs/                # README images
├── samples/             # Synthetic sample quotations (A, B, C)
├── tests/               # 64 unit and integration tests
├── evaluation/          # Evaluation scripts and held-out data
├── scripts/             # Container and smoke-test scripts
├── Dockerfile
├── render.yaml          # Render deployment blueprint
└── requirements-lock.txt
```

---

## 🧪 Testing

64 automated tests cover audit correctness, boundary limits, session isolation and provider contracts.

```bash
python -m pytest -v
```

---

## 🗺️ Roadmap

- OCR support for scanned PDFs
- More requirement types and product categories
- Reranking for better retrieval on long quotes

---

## 👤 Author

**Ayush Pandey**, B.Tech in Electronics and Communication Engineering

GitHub: [@ayushpandey6714-svg](https://github.com/ayushpandey6714-svg)
