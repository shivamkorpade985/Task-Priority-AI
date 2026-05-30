import re
import spacy
import dateparser
from datetime import datetime
from config import SPACY_MODEL

_nlp = None

TIME_RE = re.compile(
    r"(tomorrow|today|tonight|next\s+\w+|this\s+\w+|by\s+[\w\s,]+?"
    r"(?=\s+and|\s*$)|in\s+\d+\s+\w+|at\s+\d+(?::\d+)?\s*(?:am|pm)?"
    r"|\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)",
    re.IGNORECASE,
)

SPLIT_RE    = re.compile(r"\b(and|also|plus|,)\b", re.IGNORECASE)
STOPWORDS   = {"and", "also", "plus", "or", "but", "the", "a", "an", "i", "we"}


def _nlp_model():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load(SPACY_MODEL)
    return _nlp


def _parse_dt(text: str) -> datetime | None:
    if not text:
        return None
    return dateparser.parse(text, settings={"PREFER_DATES_FROM": "future"})


def _time_str(text: str) -> str | None:
    m = TIME_RE.search(text)
    return m.group(0) if m else None


def _extract_task_span(doc) -> str:
    """Use dependency parsing: find root verb's object or root noun."""
    for token in doc:
        if token.dep_ == "ROOT":
            # collect the subtree of the direct object
            for child in token.children:
                if child.dep_ in ("dobj", "nsubj", "attr", "nsubjpass"):
                    span = doc[child.left_edge.i: child.right_edge.i + 1]
                    return span.text
            return token.text
    # fallback: first noun chunk
    chunks = list(doc.noun_chunks)
    return chunks[0].text if chunks else doc.text


def _clean(text: str) -> str:
    return TIME_RE.sub("", text).strip(" ,.")


def extract(text: str) -> list[dict]:
    nlp = _nlp_model()
    segments = [s.strip() for s in SPLIT_RE.split(text) if s.strip() and len(s.strip()) > 2]
    results = []

    for seg in segments:
        if seg.lower().strip() in STOPWORDS:
            continue
        doc = nlp(seg)
        task_name = _clean(_extract_task_span(doc)) or _clean(seg)
        if not task_name or task_name.lower() in STOPWORDS:
            continue
        time_str = _time_str(seg)
        deadline = _parse_dt(time_str)
        results.append({
            "task":      task_name,
            "time_str":  time_str,
            "deadline":  deadline,
            "raw":       seg,
        })

    return results
