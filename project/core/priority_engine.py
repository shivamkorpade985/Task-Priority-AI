import pickle
import numpy as np
from datetime import datetime
from config import (
    IMPORTANCE_MODEL_PATH, VECTORIZER_PATH,
    INTENT_MODEL_PATH, INTENT_VECTORIZER_PATH,
    IMPORTANCE_CLASSES, INTENT_SCORE_MAP,
    URGENCY_THRESHOLDS, PRIORITY_LEVELS,
)
from core.adaptive_model import predict

_importance_model = None
_vectorizer       = None
_intent_model     = None
_intent_vec       = None


def _load_pkl(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def _models():
    global _importance_model, _vectorizer, _intent_model, _intent_vec
    if _importance_model is None:
        _importance_model = _load_pkl(IMPORTANCE_MODEL_PATH)
        _vectorizer       = _load_pkl(VECTORIZER_PATH)
        _intent_model     = _load_pkl(INTENT_MODEL_PATH)
        _intent_vec       = _load_pkl(INTENT_VECTORIZER_PATH)
    return _importance_model, _vectorizer, _intent_model, _intent_vec


def _urgency(deadline: datetime | None) -> float:
    if deadline is None:
        return 0.1
    hours = max((deadline - datetime.now()).total_seconds() / 3600, 0)
    if hours <= URGENCY_THRESHOLDS["critical"]: return 1.0
    if hours <= URGENCY_THRESHOLDS["high"]:     return 0.7
    if hours <= URGENCY_THRESHOLDS["medium"]:   return 0.4
    if hours <= URGENCY_THRESHOLDS["low"]:      return 0.2
    return 0.1


def _importance(text: str) -> float:
    imp_m, vec, _, _ = _models()
    x = vec.transform([text])
    cls = int(imp_m.predict(x)[0])
    return IMPORTANCE_CLASSES.get(cls, 0.2)


def _intent(text: str) -> float:
    _, _, int_m, int_v = _models()
    x = int_v.transform([text])
    cls = str(int_m.predict(x)[0])
    return INTENT_SCORE_MAP.get(cls, 0.4)


def _priority_level(score: float) -> str:
    for threshold, label in PRIORITY_LEVELS:
        if score >= threshold:
            return label
    return "LOW"


def _explain(urgency: float, importance: float, intent: str,
             context: float, history: float) -> str:
    parts = []
    if urgency >= 0.7:   parts.append("due soon")
    if importance >= 0.6: parts.append("high importance")
    if intent == "DO":   parts.append("action required")
    if context >= 0.6:   parts.append("repeated delay")
    if history >= 0.6:   parts.append("frequently incomplete")
    return " + ".join(parts).capitalize() if parts else "Normal priority"


def score_task(task: dict, context_score: float, history_score: float) -> dict:
    text     = task.get("task", "")
    deadline = task.get("deadline")

    u = _urgency(deadline)
    i = _importance(text)

    _, _, int_m, int_v = _models()
    intent_cls = str(int_m.predict(int_v.transform([text]))[0])
    n = _intent(text)

    features = [u, i, n, context_score, history_score]
    score    = min(max(predict(features), 0.0), 1.0)
    level    = _priority_level(score)
    reason   = _explain(u, i, intent_cls, context_score, history_score)

    return {
        "task":           text,
        "priority_score": round(score, 4),
        "priority_level": level,
        "time":           task.get("time_str"),
        "deadline":       task.get("deadline"),
        "reason":         reason,
        "features":       features,
    }
