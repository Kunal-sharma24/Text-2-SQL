from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.schemas import CopilotResponse, QueryRequest, QueryResponse
from app.services.db_services import get_schema_context
from app.services.llm_agent import generate_and_run_sql
from app.services.router_agent import handle_copilot_query
from app.core.config import settings

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
print("CORS Origins:", origins)

app = FastAPI(title="AI Revenue & Operations Copilot", version="1.0.0")

# Allow React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/schema")
def schema():
    return {"schema": get_schema_context()}


@app.post("/api/query", response_model=QueryResponse)
def run_text_to_sql(payload: QueryRequest):
    try:
        return generate_and_run_sql(payload.question)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/copilot", response_model=CopilotResponse)
def run_copilot(payload: QueryRequest):
    try:
        return handle_copilot_query(payload.question)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))