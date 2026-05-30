import os
import json
import pickle
import numpy as np
from datetime import datetime
from sklearn.linear_model import LinearRegression
from config import ADAPTIVE_MODEL_PATH, FALLBACK_WEIGHTS, RETRAIN_EVERY_N
from database import get_db

_model: LinearRegression | None = None


def _load() -> LinearRegression | None:
    if os.path.exists(ADAPTIVE_MODEL_PATH):
        with open(ADAPTIVE_MODEL_PATH, "rb") as f:
            return pickle.load(f)
    return None


def _save(model: LinearRegression) -> None:
    os.makedirs(os.path.dirname(ADAPTIVE_MODEL_PATH), exist_ok=True)
    with open(ADAPTIVE_MODEL_PATH, "wb") as f:
        pickle.dump(model, f)


def get_model() -> LinearRegression | None:
    global _model
    if _model is None:
        _model = _load()
    return _model


def predict(features: list[float]) -> float:
    model = get_model()
    if model is None:
        w = FALLBACK_WEIGHTS
        return round(float(np.dot(w, features)), 4)
    x = np.array(features).reshape(1, -1)
    return round(float(model.predict(x)[0]), 4)


def append_feedback(features: list[float], true_score: float) -> int:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO feedback (features, score, timestamp)
            VALUES (?, ?, ?)
        """, (json.dumps(features), true_score, datetime.now().isoformat()))
        conn.commit()
        
        # Return total count
        count = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
        return count


def retrain_if_ready() -> bool:
    global _model
    
    with get_db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
        if count < RETRAIN_EVERY_N:
            return False
        
        rows = conn.execute("SELECT features, score FROM feedback").fetchall()
        X = np.array([json.loads(row["features"]) for row in rows])
        y = np.array([row["score"] for row in rows])
    
    model = LinearRegression().fit(X, y)
    _save(model)
    _model = model
    return True