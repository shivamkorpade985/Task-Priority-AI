from fastapi import APIRouter
from api.models import AnalyticsResponse
from core.memory import get_all_tasks
from integrations.reminder import _parse_deadline
from utils.helpers import hours_until
from datetime import datetime

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _is_overdue(task: dict) -> bool:
    dt = _parse_deadline(task.get("deadline"))
    if dt is None:
        return False
    return dt < datetime.now() and not task.get("done")


@router.get("", response_model=AnalyticsResponse)
def get_analytics():
    tasks = get_all_tasks()
    total = len(tasks)
    done = sum(1 for t in tasks.values() if t.get("done"))
    pending = total - done
    overdue = sum(1 for t in tasks.values() if _is_overdue(t))

    by_priority: dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    scores = []
    for t in tasks.values():
        label = t.get("priority_label", "LOW")
        by_priority[label] = by_priority.get(label, 0) + 1
        scores.append(t.get("priority_score", 0))

    avg_score = round(sum(scores) / total, 2) if total else 0.0
    completion_rate = round(done / total * 100, 1) if total else 0.0

    return AnalyticsResponse(
        total=total,
        done=done,
        pending=pending,
        by_priority=by_priority,
        overdue=overdue,
        completion_rate=completion_rate,
        avg_priority_score=avg_score,
    )


@router.get("/breakdown")
def priority_breakdown():
    tasks = get_all_tasks()
    breakdown = {}
    for t in tasks.values():
        label = t.get("priority_label", "LOW")
        breakdown.setdefault(label, []).append({
            "task": t["task"],
            "deadline": t.get("deadline"),
            "score": t.get("priority_score"),
            "done": t.get("done"),
        })
    return breakdown


@router.get("/timeline")
def deadline_timeline():
    tasks = get_all_tasks()
    timeline = []
    for tid, t in tasks.items():
        dt = _parse_deadline(t.get("deadline"))
        hours = hours_until(dt)
        timeline.append({
            "id": tid,
            "task": t["task"],
            "deadline": t.get("deadline"),
            "hours_remaining": round(hours, 1) if hours != float("inf") else None,
            "done": t.get("done"),
        })
    timeline.sort(key=lambda x: (x["hours_remaining"] is None, x["hours_remaining"] or 0))
    return {"timeline": timeline}
