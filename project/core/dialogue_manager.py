from nlp.time_parser import parse_time, extract_time_string
from utils.helpers import format_datetime


def ask_for_deadline(task_name: str) -> str | None:
    print(f"\n⏰ No deadline found for: '{task_name}'")
    user_input = input("   Enter deadline (or press Enter to skip): ").strip()
    return user_input if user_input else None


def ask_for_priority_override(task_name: str, current_score: float) -> float | None:
    print(f"\n🔧 Task: '{task_name}' | Current priority score: {current_score}")
    user_input = input("   Override priority score (1-10) or press Enter to keep: ").strip()
    if user_input:
        try:
            val = float(user_input)
            if 1 <= val <= 10:
                return val
            print("   Invalid range. Keeping original.")
        except ValueError:
            print("   Invalid input. Keeping original.")
    return None


def confirm_tasks(tasks: list[dict]) -> list[dict]:
    print("\n📋 Extracted tasks:")
    for i, task in enumerate(tasks):
        deadline_str = format_datetime(task.get("deadline"))
        print(f"  [{i+1}] {task['task']} | Deadline: {deadline_str}")

    user_input = input("\nLooks correct? (yes/no): ").strip().lower()
    if user_input in ("no", "n"):
        tasks = _edit_tasks(tasks)
    return tasks


def _edit_tasks(tasks: list[dict]) -> list[dict]:
    print("Enter task number to edit, or press Enter to continue:")
    while True:
        choice = input("  Task #: ").strip()
        if not choice:
            break
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(tasks):
                new_name = input(f"  New name for '{tasks[idx]['task']}' (Enter to keep): ").strip()
                if new_name:
                    tasks[idx]["task"] = new_name
                new_time = input("  New deadline (Enter to keep): ").strip()
                if new_time:
                    tasks[idx]["deadline"] = parse_time(new_time)
                    tasks[idx]["time_str"] = new_time
        except (ValueError, IndexError):
            print("  Invalid selection.")
    return tasks


def fill_missing_deadlines(tasks: list[dict]) -> list[dict]:
    for task in tasks:
        if task.get("deadline") is None:
            raw = ask_for_deadline(task["task"])
            if raw:
                task["deadline"] = parse_time(raw)
                task["time_str"] = raw
    return tasks
