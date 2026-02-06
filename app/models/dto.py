from datetime import datetime

from pydantic import BaseModel, Field


class ExperienceUpsertRequest(BaseModel):
    title: str
    problem: str
    analysis_process: str = ""
    solution: str
    takeaways: str = ""
    tags: list[str] = Field(default_factory=list)
    author: str


class ExperienceResponse(BaseModel):
    id: int
    title: str
    problem: str
    analysis_process: str
    solution: str
    takeaways: str
    tags: list[str]
    author: str
    created_at: datetime
    updated_at: datetime


class SearchRequest(BaseModel):
    query: str
    tags: list[str] = Field(default_factory=list)
    top_k: int = 5


class SearchHit(BaseModel):
    score: float
    chunk_id: int
    experience_id: int
    title: str
    chunk_text: str
    tags: list[str]
    author: str
    updated_at: datetime


class SearchResponse(BaseModel):
    hits: list[SearchHit]


class UpsertResponse(BaseModel):
    experience_id: int
    chunk_count: int


class TagListResponse(BaseModel):
    tags: list[str]
