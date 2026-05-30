from fastapi import APIRouter, HTTPException
from api.models import TaskCreateRequest, TaskUpdateRequest
from core.memory import (
    get_all_tasks, add_tasks, mark_done,
    delete_task, update_priority, clear_all_tasks,
)
from core.priority_engine import rank_tasks, label_priority, compute_priority
from nlp.time_parser import parse_time
from utils.helpers import format_datetime, generate_task_id, load_tasks, save_tasks
from integrations.reminder import get_critical_reminders

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("")
def list_tasks(label: str = None, done: bool = None):
    tasks = get_all_tasks()
    result = list(tasks.items())
    if label:
        result = [(k, v) for k, v in result if v.get("priority_label") == label.upper()]
    if done is not None:
        result = [(k, v) for k, v in result if v.get("done") == done]
    sorted_result = sorted(result, key=lambda x: x[1].get("priority_score", 0), reverse=True)
    return {"total": len(sorted_result), "tasks": [{"id": k, **v} for k, v in sorted_result]}


@router.post("", status_code=201)
def create_task(req: TaskCreateRequest):
    dt = parse_time(req.deadline) if req.deadline else None
    task = {
        "task": req.task,
        "deadline": dt,
        "time_str": req.deadline,
        "raw_segment": req.task,
    }
    ranked = rank_tasks([task])
    if req.priority_score:
        ranked[0]["priority_score"] = req.priority_score
        ranked[0]["priority_label"] = label_priority(req.priority_score)
    saved = add_tasks(ranked)
    new_id = next(k for k in saved if req.task[:10] in k)
    return {"id": new_id, **saved[new_id]}


@router.get("/reminders")
def get_reminders():
    tasks = get_all_tasks()
    critical = get_critical_reminders(tasks)
    return {"count": len(critical), "reminders": critical}


@router.get("/{task_id}")
def get_task(task_id: str):
    tasks = get_all_tasks()
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task_id, **tasks[task_id]}


@router.patch("/{task_id}")
def update_task(task_id: str, req: TaskUpdateRequest):
    tasks = load_tasks()
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    t = tasks[task_id]
    if req.task is not None:
        t["task"] = req.task
    if req.deadline is not None:
        dt = parse_time(req.deadline)
        t["deadline"] = format_datetime(dt)
        t["time_str"] = req.deadline
    if req.done is not None:
        t["done"] = req.done
    if req.priority_score is not None:
        t["priority_score"] = req.priority_score
        t["priority_label"] = label_priority(req.priority_score)
    save_tasks(tasks)
    return {"id": task_id, **t}


@router.delete("/{task_id}")
def remove_task(task_id: str):
    if not delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": task_id}


@router.delete("")
def remove_all_tasks():
    clear_all_tasks()
    return {"cleared": True}
