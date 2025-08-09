from pydantic import BaseModel
from typing import List, Optional


class IngestResponse(BaseModel):
    message: str
    filename: str


class Source(BaseModel):
    source: str
    page: Optional[int] = None
    text: str
    score: float


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    session_id: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
