from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)


class QueryResponse(BaseModel):
    question: str
    sql: str
    columns: list[str]
    rows: list[dict]
    row_count: int
    retries: int
    latency_ms: float

class Citation(BaseModel):
    source: str
    text: str
    score: float


class CopilotResponse(BaseModel):
    question: str
    route: str
    answer: str | None = None
    citations: list[Citation] = []
    sql: str | None = None
    columns: list[str] = []
    rows: list[dict] = []
    row_count: int = 0
    retries: int = 0
    latency_ms: float