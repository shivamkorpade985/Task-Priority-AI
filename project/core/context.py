from datetime import datetime
from database import get_db

_KEYWORD_BOOST = {
    "exam": 0.3, "assignment": 0.25, "deadline": 0.3,
    "interview": 0.3, "presentation": 0.2, "report": 0.15,
    "meeting": 0.1, "review": 0.1,
}


def _keyword_boost(text: str) -> float:
    lower = text.lower()
    return min(sum(v for k, v in _KEYWORD_BOOST.items() if k in lower), 0.4)


def get_context_score(task_name: str) -> float:
    lower = task_name.lower()
    
    with get_db() as conn:
        rows = conn.execute(
            "SELECT done, ignored FROM history WHERE LOWER(task) LIKE ?",
            (f"%{lower}%",)
        ).fetchall()
    
    if not rows:
        return round(_keyword_boost(task_name), 4)
    
    incomplete = sum(1 for r in rows if not r["done"])
    ignored = sum(1 for r in rows if r["ignored"])
    total = len(rows)
    
    repeat_score = min(incomplete / total, 1.0) * 0.5
    ignore_penalty = min(ignored / total, 1.0) * 0.2
    keyword_score = _keyword_boost(task_name)
    
    return round(min(repeat_score - ignore_penalty + keyword_score, 1.0), 4)


def get_history_score(task_name: str) -> float:
    lower = task_name.lower()
    
    with get_db() as conn:
        rows = conn.execute(
            "SELECT done FROM history WHERE LOWER(task) LIKE ?",
            (f"%{lower}%",)
        ).fetchall()
    
    if not rows:
        return 0.0
    
    incomplete = sum(1 for r in rows if not r["done"])
    return round(min(incomplete / len(rows), 1.0), 4)


def log_task(task_name: str, done: bool = False, ignored: bool = False) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO history (task, done, ignored, timestamp)
            VALUES (?, ?, ?, ?)
        """, (task_name, done, ignored, datetime.now().isoformat()))
        conn.commit()


def batch_log_tasks(tasks: list[dict]) -> None:
    """Batch insert multiple history records."""
    timestamp = datetime.now().isoformat()
    with get_db() as conn:
        conn.executemany("""
            INSERT INTO history (task, done, ignored, timestamp)
            VALUES (?, ?, ?, ?)
        """, [(t["task"], t.get("done", False), t.get("ignored", False), timestamp) 
              for t in tasks])
        conn.commit()