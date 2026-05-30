from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from database import DB_PATH
import os
from api.schemas import (
    ProcessRequest, ProcessResponse, TaskResult,
    FeedbackRequest, FeedbackResponse,
    AnalyticsSummaryResponse, HistoryTaskRequest,
    TaskPatchRequest, StoredTask,
)
from nlp.extractor import extract
from core.priority_engine import score_task
from core.context import get_context_score, get_history_score, log_task
from core.adaptive_model import append_feedback, retrain_if_ready
from core.memory import (
    add_tasks, get_all_tasks, get_task, get_tasks_filtered,
    update_task, mark_done, delete_task, clear_all_tasks,
)
from analytics.tracker import (
    log_request, get_summary, get_recent,
    get_timeline, get_task_frequency, get_feature_averages,
)

router = APIRouter()


# ── Process ──────────────────────────────────────────────────────────────────

@router.post("/process", response_model=ProcessResponse)
def process(req: ProcessRequest, store: bool = True):
    raw_tasks = extract(req.text)
    if not raw_tasks:
        raise HTTPException(status_code=422, detail="No tasks could be extracted.")

    outputs = []
    for t in raw_tasks:
        ctx    = get_context_score(t["task"])
        hist   = get_history_score(t["task"])
        result = score_task(t, ctx, hist)
        result["source"] = "chat"
        outputs.append(result)

    # Single batch write instead of 3 separate writes
    saved_ids = []
    if store:
        log_request(req.text, raw_tasks, outputs)  # analytics.json
        saved = add_tasks(outputs)                 # tasks.json
        saved_ids = list(saved.keys())
        # Skip individual log_task calls to avoid excessive history.json writes

    return ProcessResponse(
        results=[
            TaskResult(
                task=o["task"],
                priority_score=o["priority_score"],
                priority_level=o["priority_level"],
                time=o.get("time"),
                reason=o["reason"],
            )
            for o in outputs
        ],
        saved_ids=saved_ids,
    )


# ── Tasks CRUD ───────────────────────────────────────────────────────────────

@router.get("/tasks", response_model=list[StoredTask])
def list_tasks(
    done:  bool | None = Query(None),
    level: str  | None = Query(None),
):
    items = get_tasks_filtered(done=done, level=level)
    return [
        StoredTask(
            id=t["id"],
            task=t["task"],
            deadline=t.get("deadline"),
            time_str=t.get("time_str"),
            priority_score=t.get("priority_score", 0),
            priority_level=t.get("priority_level", "LOW"),
            reason=t.get("reason", ""),
            features=t.get("features", []),
            source=t.get("source", "chat"),
            done=t.get("done", False),
            created_at=t.get("created_at", ""),
            updated_at=t.get("updated_at", ""),
        )
        for t in items
    ]


@router.get("/tasks/{task_id}", response_model=StoredTask)
def get_one_task(task_id: str):
    t = get_task(task_id)
    if not t:
        raise HTTPException(status_code=404, detail="Task not found")
    return StoredTask(
        id=task_id,
        task=t["task"],
        deadline=t.get("deadline"),
        time_str=t.get("time_str"),
        priority_score=t.get("priority_score", 0),
        priority_level=t.get("priority_level", "LOW"),
        reason=t.get("reason", ""),
        features=t.get("features", []),
        source=t.get("source", "chat"),
        done=t.get("done", False),
        created_at=t.get("created_at", ""),
        updated_at=t.get("updated_at", ""),
    )


@router.patch("/tasks/{task_id}", response_model=StoredTask)
def patch_task(task_id: str, req: TaskPatchRequest):
    updated = update_task(task_id, req.model_dump(exclude_none=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return StoredTask(
        id=task_id,
        task=updated["task"],
        deadline=updated.get("deadline"),
        time_str=updated.get("time_str"),
        priority_score=updated.get("priority_score", 0),
        priority_level=updated.get("priority_level", "LOW"),
        reason=updated.get("reason", ""),
        features=updated.get("features", []),
        source=updated.get("source", "chat"),
        done=updated.get("done", False),
        created_at=updated.get("created_at", ""),
        updated_at=updated.get("updated_at", ""),
    )


@router.post("/tasks/{task_id}/done", response_model=StoredTask)
def complete_task(task_id: str):
    updated = mark_done(task_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return StoredTask(
        id=task_id,
        task=updated["task"],
        deadline=updated.get("deadline"),
        time_str=updated.get("time_str"),
        priority_score=updated.get("priority_score", 0),
        priority_level=updated.get("priority_level", "LOW"),
        reason=updated.get("reason", ""),
        features=updated.get("features", []),
        source=updated.get("source", "chat"),
        done=updated.get("done", False),
        created_at=updated.get("created_at", ""),
        updated_at=updated.get("updated_at", ""),
    )


@router.delete("/tasks/{task_id}", status_code=204)
def remove_task(task_id: str):
    if not delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")


@router.delete("/tasks", status_code=204)
def remove_all():
    clear_all_tasks()


# ── Feedback ─────────────────────────────────────────────────────────────────

@router.post("/feedback", response_model=FeedbackResponse)
def feedback(req: FeedbackRequest):
    raw_tasks = extract(req.task)
    if not raw_tasks:
        raise HTTPException(status_code=422, detail="Could not parse task.")
    t      = raw_tasks[0]
    result = score_task(t, get_context_score(t["task"]), get_history_score(t["task"]))
    total  = append_feedback(result["features"], req.true_priority)
    return FeedbackResponse(stored=True, total=total, retrained=retrain_if_ready())


# ── Analytics ────────────────────────────────────────────────────────────────

@router.get("/analytics", response_model=AnalyticsSummaryResponse)
def analytics_summary():
    data = get_summary()
    return AnalyticsSummaryResponse(
        total_requests=data.get("total_requests", 0),
        total_tasks=data.get("total_tasks", 0),
        avg_priority_score=data.get("avg_priority_score", 0.0),
        by_level=data.get("by_level", {}),
        last_request=data.get("last_request"),
    )


@router.get("/analytics/recent")
def analytics_recent(n: int = 10):
    return {"records": get_recent(n)}


@router.get("/analytics/timeline")
def analytics_timeline():
    return {"timeline": get_timeline()}


@router.get("/analytics/tasks")
def analytics_tasks():
    return {"tasks": get_task_frequency()}


@router.get("/analytics/features")
def analytics_features():
    return get_feature_averages()


# ── History / Health ─────────────────────────────────────────────────────────

@router.post("/history/log")
def history_log(req: HistoryTaskRequest):
    log_task(req.task, done=req.done, ignored=req.ignored)
    return {"logged": True, "task": req.task}


@router.post("/history/batch")
def history_batch_log(tasks: list[HistoryTaskRequest]):
    """Batch log multiple task status updates to reduce database I/O."""
    from core.context import batch_log_tasks
    batch_log_tasks([{"task": t.task, "done": t.done, "ignored": t.ignored} for t in tasks])
    return {"logged": len(tasks), "tasks": [t.task for t in tasks]}


@router.get("/health")
def health():
    from config import APP_NAME, VERSION
    return {"status": "ok", "app": APP_NAME, "version": VERSION}


@router.post("/admin/flush")
def force_flush_analytics():
    """SQLite writes are immediate, no flushing needed."""
    return {"flushed": True, "message": "SQLite writes are immediate"}


@router.post("/admin/migrate")
def migrate_from_json():
    """One-time migration from JSON files to SQLite."""
    from database import migrate_from_json
    try:
        migrate_from_json()
        return {"migrated": True, "message": "Migration completed successfully"}
    except Exception as e:
        return {"migrated": False, "error": str(e)}


@router.post("/admin/migrate")
def migrate_from_json():
    """One-time migration from JSON files to SQLite."""
    from database import migrate_from_json
    try:
        migrate_from_json()
        return {"migrated": True, "message": "Migration completed successfully"}
    except Exception as e:
        return {"migrated": False, "error": str(e)}
    """Show SQLite database statistics."""
    from database import get_db
    
    with get_db() as conn:
        tasks_count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        analytics_count = conn.execute("SELECT COUNT(*) FROM analytics").fetchone()[0]
        history_count = conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]
        feedback_count = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
        
        # Get database file size
        db_size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
    
    return {
        "database_path": DB_PATH,
        "database_size_kb": round(db_size / 1024, 2),
        "tables": {
            "tasks": tasks_count,
            "analytics": analytics_count,
            "history": history_count,
            "feedback": feedback_count,
        },
        "message": "SQLite provides ACID transactions and efficient storage"
    }
