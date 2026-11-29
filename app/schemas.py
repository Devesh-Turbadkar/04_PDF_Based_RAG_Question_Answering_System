from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class SourceItem(BaseModel):
    filename: str
    chunk_index: int
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


class DocumentItem(BaseModel):
    id: int
    filename: str
    chunk_count: int
    created_at: str
