import spacy
from config import SPACY_MODEL

_nlp = None


def get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load(SPACY_MODEL)
    return _nlp


def parse(text: str) -> spacy.tokens.Doc:
    return get_nlp()(text)


def extract_noun_chunks(text: str) -> list[str]:
    doc = parse(text)
    return [chunk.text.lower() for chunk in doc.noun_chunks]


def extract_verbs(text: str) -> list[str]:
    doc = parse(text)
    return [
        token.lemma_.lower()
        for token in doc
        if token.pos_ == "VERB" and not token.is_stop
    ]


def extract_entities(text: str) -> list[tuple[str, str]]:
    doc = parse(text)
    return [(ent.text, ent.label_) for ent in doc.ents]


def split_sentences(text: str) -> list[str]:
    doc = parse(text)
    return [sent.text.strip() for sent in doc.sents]
