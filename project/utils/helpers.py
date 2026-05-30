import json
import os
from datetime import datetime
from config import TASKS_FILE


def _ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)


def load_tasks() -> dict:
    if not os.path.exists(TASKS_FILE):
        return {}
    with open(TASKS_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks: dict) -> None:
    _ensure_dir(TASKS_FILE)
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2, default=str)


def format_datetime(dt: datetime) -> str:
    if dt is None:
        return None
    return dt.strftime("%Y-%m-%d %H:%M")


def hours_until(dt: datetime) -> float:
    if dt is None:
        return float("inf")
    delta = dt - datetime.now()
    return max(delta.total_seconds() / 3600, 0)


def generate_task_id(task_name: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:18]
    slug = task_name.lower().replace(" ", "_")[:20]
    return f"{slug}_{timestamp}"


def print_separator(char: str = "-", length: int = 50) -> None:
    print(char * length)
