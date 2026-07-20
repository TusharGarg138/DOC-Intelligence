"""API request and response schemas."""
from pydantic import BaseModel


class UploadResponse(BaseModel):
    doc_id: str
    filename: str
    page_count: int
    chunk_count: int
    status: str


class AskRequest(BaseModel):
    doc_id: str
    question: str


class Citation(BaseModel):
    page_number: int
    snippet: str
    relevance_score: float


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    doc_id: str


class SummaryResponse(BaseModel):
    doc_id: str
    overview: str
    highlights: list[str]
    key_details: list[str]
    takeaways: list[str]


class MetricItem(BaseModel):
    name: str
    value: float
    unit: str
    context: str


class KeyFact(BaseModel):
    label: str
    value: str


class TableData(BaseModel):
    title: str
    headers: list[str]
    rows: list[list[str]]


class DashboardResponse(BaseModel):
    doc_id: str
    metrics: list[MetricItem]
    key_facts: list[KeyFact]
    tables: list[TableData]


class DocumentMeta(BaseModel):
    doc_id: str
    filename: str
    page_count: int
    chunk_count: int
    upload_time: str

