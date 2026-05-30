import re
import dateparser
from datetime import datetime


TIME_PATTERNS = re.compile(
    r"(tomorrow|today|tonight|next\s+\w+|this\s+\w+|on\s+\w+day|"
    r"by\s+[\w\s]+|in\s+\d+\s+\w+|at\s+\d+(?::\d+)?\s*(?:am|pm)?|"
    r"\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)",
    re.IGNORECASE,
)

DATEPARSER_SETTINGS = {
    "PREFER_DATES_FROM": "future",
    "RETURN_AS_TIMEZONE_AWARE": False,
}


def extract_time_string(text: str) -> str | None:
    match = TIME_PATTERNS.search(text)
    return match.group(0) if match else None


def parse_time(time_str: str) -> datetime | None:
    if not time_str:
        return None
    return dateparser.parse(time_str, settings=DATEPARSER_SETTINGS)


def bind_time_to_segment(segment: str) -> datetime | None:
    time_str = extract_time_string(segment)
    return parse_time(time_str)


def bind_times(tasks: list[dict]) -> list[dict]:
    for task in tasks:
        segment = task.get("raw_segment", task.get("task", ""))
        dt = bind_time_to_segment(segment)
        task["deadline"] = dt
        task["time_str"] = extract_time_string(segment)
    return tasks
