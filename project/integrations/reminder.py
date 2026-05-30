from datetime import datetime
from utils.helpers import hours_until, print_separator
from config import URGENCY_THRESHOLDS


def _urgency_label(hours: float) -> str:
    if hours <= URGENCY_THRESHOLDS["critical"]:
        return "🔴 CRITICAL"
    elif hours <= URGENCY_THRESHOLDS["high"]:
        return "🟠 HIGH"
    elif hours <= URGENCY_THRESHOLDS["medium"]:
        return "🟡 MEDIUM"
    else:
        return "🟢 LOW"


def _parse_deadline(deadline_str: str | None) -> datetime | None:
    if not deadline_str or deadline_str == "No deadline":
        return None
    try:
        return datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def simulate_reminders(tasks: dict) -> None:
    print_separator("=")
    print("🔔 REMINDERS")
    print_separator("=")

    pending = [t for t in tasks.values() if not t.get("done")]
    if not pending:
        print("  No pending tasks.")
        return

    for task in pending:
        dt = _parse_deadline(task.get("deadline"))
        hours = hours_until(dt)
        label = _urgency_label(hours)

        if hours == float("inf"):
            time_msg = "No deadline set"
        elif hours < 1:
            time_msg = "Due in less than 1 hour!"
        else:
            time_msg = f"Due in ~{hours:.1f} hours"

        print(f"  {label} | {task['task']} | {time_msg}")

    print_separator()


def get_critical_reminders(tasks: dict) -> list[dict]:
    critical = []
    for tid, task in tasks.items():
        dt = _parse_deadline(task.get("deadline"))
        hours = hours_until(dt)
        if hours <= URGENCY_THRESHOLDS["critical"] and not task.get("done"):
            critical.append({"id": tid, **task})
    return critical
