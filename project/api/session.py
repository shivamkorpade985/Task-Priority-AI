from collections import defaultdict

_store: dict[str, list[dict]] = defaultdict(list)


def get_history(session_id: str) -> list[dict]:
    return _store[session_id]


def append_history(session_id: str, entry: dict) -> None:
    _store[session_id].append(entry)


def clear_history(session_id: str) -> None:
    _store[session_id] = []


def all_sessions() -> list[str]:
    return list(_store.keys())
