import time
from google import genai
from google.genai import types

from app.core.config import settings
from app.services.db_services import get_schema_context, execute_query
from app.services.sql_guard import validate_read_only_sql

client = genai.Client(api_key=settings.gemini_api_key)

SYSTEM_PROMPT = """You are a senior PostgreSQL analytics engineer.
Given a database schema and a user question, output ONLY a single valid PostgreSQL SELECT query.
Rules:
- Use only the tables and columns shown in the schema.
- Do NOT wrap the output in markdown fences or explanations.
- Add sensible column aliases and ORDER BY when helpful."""


def generate_and_run_sql(question: str, max_retries: int = 3) -> dict:
    start = time.perf_counter()
    schema = get_schema_context()
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Schema:\n{schema}\n\nQuestion: {question}")],
        )
    ]

    last_error = None
    sql = ""

    for attempt in range(1, max_retries + 1):
        resp = client.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0,
            ),
        )
        raw_sql = (resp.text or "").strip()
        # Strip accidental markdown fences if the model adds them
        if raw_sql.startswith("```"):
            raw_sql = raw_sql.strip("`").removeprefix("sql").strip()

        try:
            sql = validate_read_only_sql(raw_sql)
            columns, rows = execute_query(sql)
            return {
                "question": question,
                "sql": sql,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "retries": attempt - 1,
                "latency_ms": round((time.perf_counter() - start) * 1000, 1),
            }
        except Exception as exc:
            last_error = str(exc)
            contents.append(
                types.Content(role="model", parts=[types.Part.from_text(text=raw_sql)])
            )
            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text=f"That query failed with error: {last_error}\nFix it and return ONLY the corrected SQL."
                        )
                    ],
                )
            )

    raise RuntimeError(f"Failed after {max_retries} attempts. Last error: {last_error}")