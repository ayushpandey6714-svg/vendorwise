"""Presentation only. Every extraction, comparison and answer comes from FastAPI."""
import html
import os
from pathlib import Path

import httpx
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False)
BASE = os.getenv("VENDORWISE_API_URL", "http://127.0.0.1:8000").rstrip("/")
st.set_page_config(page_title="VendorWise", page_icon=":material/fact_check:", layout="wide")

st.markdown("""
<style>
.vw-hero {
    background: linear-gradient(135deg, #111827 0%, #0D2620 100%);
    border: 1px solid rgba(0, 212, 160, 0.25);
    border-radius: 14px;
    padding: 1.4rem 1.8rem;
    margin-bottom: 1.2rem;
}
.vw-hero h1 {
    margin: 0;
    font-size: 2rem;
    font-weight: 700;
    color: #F9FAFB;
    letter-spacing: -0.02em;
}
.vw-hero p {
    margin: 0.35rem 0 0 0;
    color: #9CA3AF;
    font-size: 0.95rem;
}
.vw-badge {
    display: inline-block;
    background: rgba(0, 212, 160, 0.14);
    color: #00D4A0;
    border: 1px solid rgba(0, 212, 160, 0.35);
    padding: 0.18rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
}
.vw-evidence {
    background: rgba(255, 255, 255, 0.03);
    border-left: 3px solid #00D4A0;
    padding: 0.65rem 0.9rem;
    border-radius: 0 8px 8px 0;
    margin: 0.35rem 0 0.75rem 0;
    font-size: 0.88rem;
    color: #E5E7EB;
    white-space: pre-wrap;
}
</style>
""", unsafe_allow_html=True)

for key, default in {"analysis_id": None, "quotes": [], "comparison": None,
                     "what_if": None, "answers": [], "report": None}.items():
    st.session_state.setdefault(key, default)


def api(method: str, path: str, **kwargs):
    try:
        response = httpx.request(method, BASE + path, timeout=600, **kwargs)
        if response.is_error:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            st.error(f"Backend returned {response.status_code}: {detail}")
            return None
        return response.text if "text/markdown" in response.headers.get("content-type", "") else response.json()
    except httpx.RequestError:
        st.error("Cannot reach the backend. Start FastAPI on 127.0.0.1:8000 and retry.")
        return None


def fmt_inr(val) -> str:
    if val is None:
        return "—"
    try:
        return f"₹{float(val):,.2f}"
    except (TypeError, ValueError):
        return str(val)


def fmt_status(status: str) -> str:
    return {"PASS": "✅ PASS", "FAIL": "❌ FAIL", "UNKNOWN": "❓ UNKNOWN"}.get(status, status)


def display_comparison(result: dict):
    offers = result["offers"]
    winner_ids = set(result["recommendation_ids"])
    winners = [o["vendor"] for o in offers if o["document_id"] in winner_ids]
    winner_text = ", ".join(winners) if winners else "No Qualified Offer"
    lowest_total = next(
        (o["audit"]["calculated_total"] for o in offers if o["document_id"] in winner_ids),
        None,
    )
    eligible_count = len(result["eligible_document_ids"])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🏆 Recommended Winner", winner_text)
    m2.metric("💰 Lowest Verified Total", fmt_inr(lowest_total))
    m3.metric("✅ Eligible Offers", f"{eligible_count} / {len(offers)}")
    m4.metric("📋 Audit Confidence", "Provisional" if result["provisional"] else "Verified")

    st.info(result["explanation"])

    rows = []
    chart_rows = []
    for offer in offers:
        audit = offer["audit"]
        is_winner = offer["document_id"] in winner_ids
        label = f"⭐ {offer['vendor']}" if is_winner else offer["vendor"]
        rows.append({
            "Vendor": label,
            **{c["requirement"].title(): fmt_status(c["status"]) for c in offer["checks"]},
            "Stated INR": fmt_inr(audit["stated_total"]),
            "Calculated INR": fmt_inr(audit["calculated_total"]),
            "Verified": "✅" if audit["comparable"] else "❌",
            "Eligible": "✅" if offer["eligible"] else "❌",
        })
        if audit["calculated_total"] is not None or audit["stated_total"] is not None:
            chart_rows.append({
                "Vendor": offer["vendor"],
                "Calculated Total (INR)": float(audit["calculated_total"] or 0),
                "Stated Total (INR)": float(audit["stated_total"] or 0),
            })

    st.dataframe(rows, hide_index=True, use_container_width=True)

    if chart_rows:
        with st.expander("📊 Visual Cost Comparison (INR)", expanded=True):
            st.bar_chart(chart_rows, x="Vendor", y=["Calculated Total (INR)", "Stated Total (INR)"], stack=False)

    for offer in offers:
        is_winner = offer["document_id"] in winner_ids
        badge = "⭐ Recommended" if is_winner else ("✅ Eligible" if offer["eligible"] else "❌ Not Eligible")
        with st.expander(f"{offer['vendor']} — {badge} · Detailed Audit & Evidence", expanded=is_winner):
            for check in offer["checks"]:
                st.markdown(f"**{check['requirement'].title()} · {fmt_status(check['status'])}** — {check['reason']}")
                for e in check["evidence"]:
                    st.caption(f"📄 {e['filename']} · PDF page {e['page']}")
                    st.markdown(f"<div class='vw-evidence'>{html.escape(e['text'])}</div>", unsafe_allow_html=True)
            audit = offer["audit"]
            if not audit["complete"]:
                st.warning("Cannot independently verify the total.")
            for issue in audit["issues"]:
                st.warning(issue)
            if audit["steps"]:
                st.markdown("**Deterministic Calculation Breakdown:**")
                for step in audit["steps"]:
                    st.markdown(f"- `{step}`")
            st.caption("Calculated results use the extracted source inputs. Tolerance: INR 0.01. Interpretations still require review.")
            with st.expander("Calculation source inputs"):
                for e in audit["source_inputs"]:
                    st.caption(f"📄 {e['filename']} · PDF page {e['page']}")
                    st.markdown(f"<div class='vw-evidence'>{html.escape(e['text'])}</div>", unsafe_allow_html=True)


st.markdown("""
<div class="vw-hero">
    <span class="vw-badge">AI Procurement Auditor · RAG + Decimal Math</span>
    <h1>VendorWise</h1>
    <p>Compare up to 5 vendor laptop quotations in INR — zero-hallucination arithmetic audit, compliance checks &amp; cited document Q&amp;A.</p>
</div>
""", unsafe_allow_html=True)

health = api("GET", "/health")
public_demo = bool(health and health.get("public_demo"))
if health:
    with st.sidebar:
        st.subheader("⚙️ Runtime")
        st.write(f"Mode: **{health['mode']}**")
        st.write(f"Embeddings: **{health['embedding_backend']}**")
        if health["mode"] == "live":
            if health.get("provider_configured"):
                st.success("AI Provider: Connected")
            else:
                st.warning("Live AI is not configured. The app owner needs to add the selected provider's API key.")
            st.caption(f"Shared AI limits: {health.get('ai_requests_per_minute', 20)} req/min · "
                       f"{health.get('ai_requests_per_day', 100)} req/24h.")
        if st.session_state.analysis_id:
            st.caption("Active Analysis ID")
            st.code(st.session_state.analysis_id, language=None)
        if st.button("New analysis", key="reset", use_container_width=True):
            for key in ("analysis_id", "quotes", "comparison", "what_if", "answers", "report"):
                del st.session_state[key]
            st.rerun()
    if health["mode"] == "fixture":
        st.info("Synthetic sample mode: no AI provider is called. Results use the supplied sample quotations.")
    else:
        st.caption("Public portfolio demo: upload only non-confidential quotations. Extracted text is sent to the configured AI provider.")

with st.container(border=True):
    st.subheader("1. Buyer Requirements & Quotations")
    st.caption("Delivery is measured in calendar days from the vendor's stated starting event. Quantities must match exactly.")
    with st.form("requirements"):
        col1, col2, col3 = st.columns(3)
        quantity = col1.number_input("Laptop quantity", min_value=1, max_value=10000, value=20)
        budget = col1.number_input("Total budget (INR)", min_value=0, max_value=1000000000, value=1200000, step=10000)
        ram = col2.number_input("Minimum RAM (GB)", min_value=1, max_value=1024, value=16)
        storage = col2.number_input("Minimum storage (GB)", min_value=1, max_value=100000, value=512)
        warranty = col3.number_input("Minimum warranty (months)", min_value=0, max_value=120, value=36)
        delivery = col3.number_input("Maximum delivery (calendar days)", min_value=1, max_value=730, value=10)
        if public_demo:
            uploads = []
            use_samples = True
            st.info("This sample demo uses Vendors A, B and C. Personal uploads are disabled.")
        else:
            uploads = st.file_uploader("Upload quotation PDFs (1 to 5)", type=["pdf"], accept_multiple_files=True,
                                       help="Up to 5 text-based PDFs, 10 MiB and 20 pages each. One INR laptop offer per PDF; scanned documents are unsupported.")
            use_samples = st.checkbox("Use the 3 synthetic sample PDFs (Vendors A, B and C)", value=False, key="use_samples")
        unavailable = not health or (health["mode"] == "live" and not health["provider_configured"])
        submitted = st.form_submit_button("Create analysis and extract", type="primary", disabled=unavailable, key="create_analysis")
    if submitted:
        if not use_samples and not 1 <= len(uploads) <= 5:
            st.error("Choose one to five PDFs, or select the synthetic demo.")
        else:
            req = {"quantity": quantity, "budget": str(budget), "min_ram_gb": ram,
                   "min_storage_gb": storage, "min_warranty_months": warranty,
                   "max_delivery_days": delivery}
            with st.spinner("Creating analysis, extracting evidence in parallel & indexing passages…"):
                created = api("POST", "/analyses", json=req)
                if created:
                    st.session_state.analysis_id = created["analysis_id"]
                    st.session_state.quotes, st.session_state.answers = [], []
                    st.session_state.comparison = st.session_state.what_if = st.session_state.report = None
                    files = ([(f"vendor_{v}.pdf", (ROOT / "samples" / f"vendor_{v}.pdf").read_bytes()) for v in "abc"]
                             if use_samples else [(f.name, f.getvalue()) for f in uploads])
                    prefix = f"/analyses/{created['analysis_id']}"
                    uploaded = api("POST", prefix + "/documents", files=[("files", (name, data, "application/pdf")) for name, data in files])
                    if uploaded:
                        result = api("POST", prefix + "/extract")
                        if result:
                            st.session_state.quotes = result
                            st.session_state.comparison = api("POST", prefix + "/compare")

if st.session_state.analysis_id and not st.session_state.quotes:
    if st.button("Retry extraction for current analysis"):
        with st.spinner("Extracting current uploaded PDFs…"):
            prefix = f"/analyses/{st.session_state.analysis_id}"
            result = api("POST", prefix + "/extract")
            if result:
                st.session_state.quotes = result
                st.session_state.comparison = api("POST", prefix + "/compare")
                st.rerun()

if st.session_state.quotes:
    prefix = f"/analyses/{st.session_state.analysis_id}"
    compare_tab, evidence_tab, whatif_tab, qa_tab = st.tabs([
        "📊 Comparison Dashboard",
        "🔍 Extracted Data & Evidence",
        "🔄 What-If Simulator",
        "💬 Document Q&A",
    ])
    with compare_tab:
        st.subheader("2. Vendor Comparison & Audit")
        if st.session_state.comparison:
            display_comparison(st.session_state.comparison)
        if st.button("Prepare Markdown report"):
            st.session_state.report = api("GET", prefix + "/report")
        if st.session_state.report:
            st.download_button("⬇️ Download audit report", st.session_state.report, "vendorwise-report.md", mime="text/markdown")
    with evidence_tab:
        st.subheader("Inspect Every Extracted Field")
        st.caption("A matching source passage confirms provenance, not that every interpretation is correct. Missing is not zero.")
        for quote in st.session_state.quotes:
            vendor_title = quote.get("vendor", {}).get("value") or quote["filename"]
            with st.expander(f"📄 {vendor_title} ({quote['filename']})", expanded=True):
                rows = [{"Field": name.replace("_", " ").title(), "Value": str(fact["value"]), "Status": fact["status"], "Note": fact["note"]}
                        for name, fact in quote.items() if isinstance(fact, dict) and "status" in fact]
                st.dataframe(rows, hide_index=True, use_container_width=True)
                fields = [name for name, fact in quote.items() if isinstance(fact, dict) and "status" in fact]
                selected = st.selectbox("Inspect source evidence for field", fields, key=f"source_{quote['document_id']}")
                for e in quote[selected]["evidence"]:
                    st.caption(f"📄 {e['filename']} · PDF page {e['page']}")
                    st.markdown(f"<div class='vw-evidence'>{html.escape(e['text'])}</div>", unsafe_allow_html=True)
                if not quote[selected]["evidence"]:
                    st.info("No supporting source text is available for this field.")
    with whatif_tab:
        st.subheader("What-If Requirement Simulator")
        st.caption("No PDF re-extraction or LLM calls. Offered quantities and prices remain fixed. Applying changes updates the current analysis.")
        current = st.session_state.comparison["requirements"]
        with st.form("whatif"):
            w1, w2, w3 = st.columns(3)
            new_budget = w1.number_input("Updated budget (INR)", min_value=0, max_value=1000000000,
                                         value=int(float(current["budget"])), step=10000, key="wi_budget")
            new_warranty = w2.slider("Updated minimum warranty (months)", 0, 120, current["min_warranty_months"], key="wi_warranty")
            new_delivery = w3.slider("Updated maximum delivery (calendar days)", 1, 730, current["max_delivery_days"], key="wi_delivery")
            changed = st.form_submit_button("Apply what-if requirements", key="apply_whatif", type="primary")
        if changed:
            result = api("POST", prefix + "/what-if", json={"budget": str(new_budget),
                         "min_warranty_months": new_warranty, "max_delivery_days": new_delivery})
            if result:
                st.session_state.what_if = result
                st.session_state.comparison = result["updated"]
                st.session_state.report = None
                st.rerun()
        if st.session_state.what_if:
            result = st.session_state.what_if
            before, after = result["previous"], result["updated"]
            def names(c, field):
                return ", ".join(o["vendor"] for o in c["offers"] if o["document_id"] in c[field]) or "None"
            c1, c2, c3 = st.columns(3)
            c1.metric("Eligible Vendors", f"{names(before, 'eligible_document_ids')} → {names(after, 'eligible_document_ids')}")
            c2.metric("Winner Shift", f"{names(before, 'recommendation_ids')} → {names(after, 'recommendation_ids')}")
            if result["savings"] is not None:
                c3.metric("Cost Delta / Savings (INR)", fmt_inr(result["savings"]))
            st.dataframe([{"Requirement": key.replace("_", " ").title(), "Previous": str(val), "Updated": str(after["requirements"][key])}
                          for key, val in before["requirements"].items()], hide_index=True, use_container_width=True)
            for change in result["changes"]:
                st.markdown(f"- {change}")
    with qa_tab:
        st.subheader("Ask the Current Analysis")
        st.caption("Try: Does Vendor B include battery replacement? · Which vendor qualifies? · Audit Vendor C's total.")
        with st.form("question"):
            question = st.text_input("Question", max_chars=2000, key="qa_question", placeholder="Ask about warranty exclusions, delivery terms, or pricing...")
            ids = {q["document_id"]: q["filename"] for q in st.session_state.quotes}
            filters = st.multiselect("Optional document filter", list(ids), format_func=lambda x: ids[x])
            ask_clicked = st.form_submit_button("Ask documents", key="ask_documents", type="primary")
        if ask_clicked and question.strip():
            with st.spinner("Retrieving evidence and running the assistant…"):
                answer = api("POST", prefix + "/ask", json={"question": question, "document_ids": filters or None})
                if answer:
                    st.session_state.answers.append((question, answer))
        for question, answer in reversed(st.session_state.answers):
            with st.container(border=True):
                st.markdown(f"#### ❓ {question}")
                st.markdown(answer["answer"])
                if answer["conflict"]:
                    st.warning("Conflicting source evidence: review all cited terms.")
                for citation in answer["citations"]:
                    st.caption(f"📄 {citation['filename']} · PDF page {citation['page']} · `{citation['citation_id']}`")
                    st.markdown(f"<div class='vw-evidence'>{html.escape(citation['text'])}</div>", unsafe_allow_html=True)
                for calculation in answer["calculations"]:
                    st.json(calculation, expanded=False)
                if answer["comparison"]:
                    display_comparison(answer["comparison"])
                with st.expander("🛠️ Assistant Tool Activity"):
                    for event in answer["activity"]:
                        st.markdown(f"- **{event['tool']}** — {event['outcome']}")
                    st.caption(f"Backend latency: {answer['latency_ms']} ms · Mode: {answer['mode']}")
