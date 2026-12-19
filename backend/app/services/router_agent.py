import time
from google import genai
from google.genai import types

from app.core.config import settings
from app.services.llm_agent import generate_and_run_sql
from app.services.rag_service import retrieve_policy_context

client = genai.Client(api_key=settings.gemini_api_key)

ROUTER_PROMPT = """Classify the user's question into EXACTLY ONE category:
- SQL_ONLY: Requires querying numeric/transactional database tables (customers, orders, products, revenue, stock, counts).
- RAG_ONLY: Requires only company policy documents (refund rules, shipping SLA, VIP discount rules, warranty terms).
- HYBRID: Requires BOTH database data AND company policy rules (e.g., "Which customers qualify for VIP Gold?", "Are any pending orders eligible for free express shipping?").

Reply with ONLY one word: SQL_ONLY, RAG_ONLY, or HYBRID."""

SYNTHESIS_PROMPT = """You are an AI Revenue & Operations Copilot.
Answer the user's question concisely using ONLY the provided SQL results and/or policy excerpts.
- When citing a policy rule, include the filename in brackets, e.g. [vip_discounts.md].
- Do not invent numbers or policies not present in the context."""


def classify_query(question: str) -> str:
    resp = client.models.generate_content(
        model=settings.gemini_model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=ROUTER_PROMPT,
            temperature=0,
        ),
    )
    route = (resp.text or "SQL_ONLY").strip().upper()
    if route not in {"SQL_ONLY", "RAG_ONLY", "HYBRID"}:
        return "SQL_ONLY"
    return route


def handle_copilot_query(question: str) -> dict:
    start = time.perf_counter()
    route = classify_query(question)

    sql_data = None
    citations = []

    if route in {"SQL_ONLY", "HYBRID"}:
        sql_data = generate_and_run_sql(question)

    if route in {"RAG_ONLY", "HYBRID"}:
        citations = retrieve_policy_context(question, top_k=3)

    # Synthesize a crisp natural-language answer for RAG and HYBRID routes
    answer = None
    if route in {"RAG_ONLY", "HYBRID"}:
        context_parts = []
        if sql_data:
            context_parts.append(f"SQL Query: {sql_data['sql']}\nRows: {sql_data['rows']}")
        if citations:
            doc_text = "\n".join(f"[{c['source']}] {c['text']}" for c in citations)
            context_parts.append(f"Policy Documents:\n{doc_text}")

        synth_resp = client.models.generate_content(
            model=settings.gemini_model,
            contents=f"Question: {question}\n\n" + "\n\n".join(context_parts),
            config=types.GenerateContentConfig(
                system_instruction=SYNTHESIS_PROMPT,
                temperature=0.2,
            ),
        )
        answer = (synth_resp.text or "").strip()

    return {
        "question": question,
        "route": route,
        "answer": answer,
        "citations": citations,
        "sql": sql_data["sql"] if sql_data else None,
        "columns": sql_data["columns"] if sql_data else [],
        "rows": sql_data["rows"] if sql_data else [],
        "row_count": sql_data["row_count"] if sql_data else 0,
        "retries": sql_data["retries"] if sql_data else 0,
        "latency_ms": round((time.perf_counter() - start) * 1000, 1),
    }