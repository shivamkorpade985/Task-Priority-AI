from pydantic import BaseModel, Field
from typing import Optional, Any


class ProcessRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)


class TaskResult(BaseModel):
    task:           str
    priority_score: float
    priority_level: str
    time:           Optional[str]
    reason:         str


class ProcessResponse(BaseModel):
    results:  list[TaskResult]
    saved_ids: list[str]


class FeedbackRequest(BaseModel):
    task:          str = Field(..., min_length=1)
    true_priority: float = Field(..., ge=0.0, le=1.0)


class FeedbackResponse(BaseModel):
    stored:    bool
    total:     int
    retrained: bool


class AnalyticsSummaryResponse(BaseModel):
    total_requests:     int
    total_tasks:        int
    avg_priority_score: float
    by_level:           dict[str, int]
    last_request:       Optional[str] = None


class HistoryTaskRequest(BaseModel):
    task:    str
    done:    bool = False
    ignored: bool = False


class TaskPatchRequest(BaseModel):
    task:           Optional[str]   = None
    deadline:       Optional[str]   = None
    priority_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    priority_level: Optional[str]   = None
    reason:         Optional[str]   = None
    done:           Optional[bool]  = None


class StoredTask(BaseModel):
    id:             str
    task:           str
    deadline:       Optional[str]
    time_str:       Optional[str]
    priority_score: float
    priority_level: str
    reason:         str
    features:       list[Any]
    source:         str
    done:           bool
    created_at:     str
    updated_at:     str
