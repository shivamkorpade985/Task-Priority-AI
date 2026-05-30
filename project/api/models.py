from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    session_id: str
    message: str
    tasks_extracted: list[dict]
    reply: str


class TaskUpdateRequest(BaseModel):
    task: Optional[str] = None
    deadline: Optional[str] = None
    priority_score: Optional[float] = Field(None, ge=1, le=10)
    done: Optional[bool] = None


class TaskCreateRequest(BaseModel):
    task: str = Field(..., min_length=1)
    deadline: Optional[str] = None
    priority_score: Optional[float] = Field(None, ge=1, le=10)


class AnalyticsResponse(BaseModel):
    total: int
    done: int
    pending: int
    by_priority: dict[str, int]
    overdue: int
    completion_rate: float
    avg_priority_score: float
