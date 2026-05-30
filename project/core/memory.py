import json
from datetime import datetime
from database import get_db
from utils.helpers import generate_task_id, format_datetime


def _now() -> str:
    return datetime.now().isoformat()


def _serialize_task(task: dict) -> dict:
    return {
        "task":           task["task"],
        "deadline":       format_datetime(task.get("deadline")),
        "time_str":       task.get("time_str"),
        "priority_score": task.get("priority_score", 0.0),
        "priority_level": task.get("priority_level", "LOW"),
        "reason":         task.get("reason", ""),
        "features":       json.dumps(task.get("features", [])),
        "source":         task.get("source", "chat"),
        "done":           False,
        "created_at":     _now(),
        "updated_at":     _now(),
    }


def add_tasks(new_tasks: list[dict]) -> dict:
    added = {}
    with get_db() as conn:
        for task in new_tasks:
            tid = generate_task_id(task["task"])
            data = _serialize_task(task)
            conn.execute("""
                INSERT INTO tasks 
                (id, task, deadline, time_str, priority_score, priority_level,
                 reason, features, source, done, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (tid, data["task"], data["deadline"], data["time_str"],
                  data["priority_score"], data["priority_level"], data["reason"],
                  data["features"], data["source"], data["done"],
                  data["created_at"], data["updated_at"]))
            added[tid] = {**data, "features": json.loads(data["features"])}
        conn.commit()
    return added


def get_all_tasks() -> dict:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY priority_score DESC").fetchall()
        return {
            row["id"]: {
                "task": row["task"],
                "deadline": row["deadline"],
                "time_str": row["time_str"],
                "priority_score": row["priority_score"],
                "priority_level": row["priority_level"],
                "reason": row["reason"],
                "features": json.loads(row["features"] or "[]"),
                "source": row["source"],
                "done": bool(row["done"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        }


def get_task(task_id: str) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            return None
        return {
            "task": row["task"],
            "deadline": row["deadline"],
            "time_str": row["time_str"],
            "priority_score": row["priority_score"],
            "priority_level": row["priority_level"],
            "reason": row["reason"],
            "features": json.loads(row["features"] or "[]"),
            "source": row["source"],
            "done": bool(row["done"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }


def update_task(task_id: str, patch: dict) -> dict | None:
    allowed = {"task", "deadline", "time_str", "priority_score",
               "priority_level", "reason", "done"}
    updates = {k: v for k, v in patch.items() if k in allowed}
    if not updates:
        return get_task(task_id)
    
    updates["updated_at"] = _now()
    set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
    values = list(updates.values()) + [task_id]
    
    with get_db() as conn:
        cursor = conn.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", values)
        if cursor.rowcount == 0:
            return None
        conn.commit()
    return get_task(task_id)


def mark_done(task_id: str) -> dict | None:
    return update_task(task_id, {"done": True})


def delete_task(task_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        return deleted


def clear_all_tasks() -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM tasks")
        conn.commit()


def get_tasks_filtered(done: bool = None, level: str = None) -> list[dict]:
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    
    if done is not None:
        query += " AND done = ?"
        params.append(done)
    
    if level:
        query += " AND priority_level = ?"
        params.append(level.upper())
    
    query += " ORDER BY priority_score DESC, created_at DESC"
    
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
        return [
            {
                "id": row["id"],
                "task": row["task"],
                "deadline": row["deadline"],
                "time_str": row["time_str"],
                "priority_score": row["priority_score"],
                "priority_level": row["priority_level"],
                "reason": row["reason"],
                "features": json.loads(row["features"] or "[]"),
                "source": row["source"],
                "done": bool(row["done"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ]