import re
from nlp.parser import extract_noun_chunks, extract_verbs, split_sentences
from config import IMPORTANCE_KEYWORDS


# Connectors that signal task boundaries
TASK_CONNECTORS = re.compile(r"\b(and|also|plus|as well as|,)\b", re.IGNORECASE)

# Time signal words to strip from task names
TIME_SIGNALS = re.compile(
    r"\b(tomorrow|today|tonight|next\s+\w+|on\s+\w+|by\s+\w+|at\s+\d+|in\s+\d+\s+\w+)\b",
    re.IGNORECASE,
)


def _is_task_word(word: str) -> bool:
    return word in IMPORTANCE_KEYWORDS or len(word.split()) <= 4


def _clean_task_name(text: str) -> str:
    cleaned = TIME_SIGNALS.sub("", text).strip(" ,.")
    return cleaned if cleaned else text.strip()


def extract_raw_segments(text: str) -> list[str]:
    parts = TASK_CONNECTORS.split(text)
    return [p.strip() for p in parts if p.strip() and len(p.strip()) > 2]


def extract_tasks_from_segment(segment: str) -> list[str]:
    chunks = extract_noun_chunks(segment)
    verbs = extract_verbs(segment)

    tasks = []
    for chunk in chunks:
        if _is_task_word(chunk):
            tasks.append(_clean_task_name(chunk))

    if not tasks:
        for verb in verbs:
            tasks.append(verb)

    return tasks


def extract_tasks(text: str) -> list[dict]:
    segments = extract_raw_segments(text)
    results = []

    for segment in segments:
        task_names = extract_tasks_from_segment(segment)
        for name in task_names:
            if name:
                results.append({"task": name, "raw_segment": segment})

    return results
