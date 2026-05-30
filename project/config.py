import os

# ── App ──────────────────────────────────────────────
APP_NAME = "Task Priority AI"
VERSION  = "2.0.0"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Paths ────────────────────────────────────────────
MODELS_DIR   = os.path.join(BASE_DIR, "models")
DATA_DIR     = os.path.join(BASE_DIR, "data")

IMPORTANCE_MODEL_PATH  = os.path.join(MODELS_DIR, "importance_model.pkl")
VECTORIZER_PATH        = os.path.join(MODELS_DIR, "vectorizer.pkl")
INTENT_MODEL_PATH      = os.path.join(MODELS_DIR, "intent_model.pkl")
INTENT_VECTORIZER_PATH = os.path.join(MODELS_DIR, "intent_vectorizer.pkl")
ADAPTIVE_MODEL_PATH    = os.path.join(MODELS_DIR, "adaptive_model.pkl")

FEEDBACK_FILE  = os.path.join(DATA_DIR, "feedback.json")
HISTORY_FILE   = os.path.join(DATA_DIR, "history.json")
ANALYTICS_FILE = os.path.join(DATA_DIR, "analytics.json")
TASKS_FILE     = os.path.join(DATA_DIR, "tasks.json")

# ── spaCy ────────────────────────────────────────────
SPACY_MODEL = "en_core_web_sm"

# ── Importance classes (from pkl) ────────────────────
IMPORTANCE_CLASSES = {0: 0.2, 1: 0.6, 2: 1.0}

# ── Intent classes (from pkl) ────────────────────────
INTENT_SCORE_MAP = {"DO": 1.0, "MEETING": 0.7, "REPLY": 0.5, "REVIEW": 0.4}

# ── Fallback weights (when adaptive model absent) ────
FALLBACK_WEIGHTS = [0.40, 0.25, 0.20, 0.15, 0.00]
# order: urgency, importance, intent, context, history

# ── Urgency thresholds (hours) ───────────────────────
URGENCY_THRESHOLDS = {"critical": 24, "high": 72, "medium": 168, "low": 720}

# ── Priority levels ──────────────────────────────────
PRIORITY_LEVELS = [
    (0.75, "CRITICAL"),
    (0.55, "HIGH"),
    (0.35, "MEDIUM"),
    (0.0,  "LOW"),
]

# ── Feedback retraining trigger ──────────────────────
RETRAIN_EVERY_N = 10
