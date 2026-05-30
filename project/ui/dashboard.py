from utils.helpers import print_separator


PRIORITY_COLORS = {
    "CRITICAL": "🔴",
    "HIGH":     "🟠",
    "MEDIUM":   "🟡",
    "LOW":      "🟢",
}

COL_WIDTHS = {"task": 28, "deadline": 18, "score": 7, "label": 10, "done": 6}


def _row(task_name: str, deadline: str, score: float, label: str, done: bool) -> str:
    icon = PRIORITY_COLORS.get(label, "⚪")
    status = "✅" if done else "⬜"
    return (
        f"  {status} "
        f"{task_name:<{COL_WIDTHS['task']}}"
        f"{deadline:<{COL_WIDTHS['deadline']}}"
        f"{score:<{COL_WIDTHS['score']}}"
        f"{icon} {label:<{COL_WIDTHS['label']}}"
    )


def _header() -> str:
    return (
        f"  {'':3}"
        f"{'TASK':<{COL_WIDTHS['task']}}"
        f"{'DEADLINE':<{COL_WIDTHS['deadline']}}"
        f"{'SCORE':<{COL_WIDTHS['score']}}"
        f"{'PRIORITY':<{COL_WIDTHS['label'] + 3}}"
    )


def render_dashboard(tasks: dict) -> None:
    print_separator("=")
    print("📊 TASK DASHBOARD")
    print_separator("=")

    if not tasks:
        print("  No tasks found.")
        print_separator()
        return

    sorted_tasks = sorted(
        tasks.items(),
        key=lambda x: x[1].get("priority_score", 0),
        reverse=True,
    )

    print(_header())
    print_separator("-")

    for task_id, task in sorted_tasks:
        print(_row(
            task_name=task.get("task", "")[:26],
            deadline=task.get("deadline", "No deadline")[:16],
            score=task.get("priority_score", 0),
            label=task.get("priority_label", "LOW"),
            done=task.get("done", False),
        ))

    print_separator()
    total = len(tasks)
    done = sum(1 for t in tasks.values() if t.get("done"))
    print(f"  Total: {total} | Done: {done} | Pending: {total - done}")
    print_separator()


def render_task_ids(tasks: dict) -> None:
    print("\n🗂  Task IDs:")
    for tid, task in tasks.items():
        print(f"  {tid[:40]} → {task['task']}")
