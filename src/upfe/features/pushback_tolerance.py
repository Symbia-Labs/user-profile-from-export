import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

from ..normalize import strip_diacritics, tokenize_words

LEXICON_PATH = Path(__file__).resolve().parent.parent / "lexicons" / "pushback_tolerance.json"
LEXICON_DATA = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
LEXICON = set(LEXICON_DATA["lexicon"])
QUESTION_REQUESTS = set(LEXICON_DATA["question_requests"])


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def _lexicon_hits(tokens: List[str]) -> Tuple[int, Counter]:
    hits = 0
    counter = Counter()
    for token in tokens:
        for target in LEXICON:
            target_clean = target.replace(" ", "")
            if levenshtein(token, target_clean) <= 1:
                hits += 1
                counter[target] += 1
                break
    return hits, counter


def _question_request_hits(text: str) -> int:
    hits = 0
    for phrase in QUESTION_REQUESTS:
        if phrase in text:
            hits += 1
    return hits


def detect(messages: List[Dict[str, str]]) -> Dict:
    user_texts = [m["text"] for m in messages if m.get("role") == "user" and m.get("text")]
    signals = 0
    lexicon_counter = Counter()
    question_requests = 0
    for text in user_texts:
        normalized = strip_diacritics(text.lower())
        question_requests += _question_request_hits(normalized)
        token_hits, hit_counts = _lexicon_hits(tokenize_words(normalized))
        signals += token_hits
        lexicon_counter.update(hit_counts)
    signals += question_requests

    total = len(user_texts)
    ratio = signals / total if total else 0.0
    if ratio >= 0.08:
        decision = "high_pushback_tolerance"
    elif ratio >= 0.02:
        decision = "medium_pushback_tolerance"
    else:
        decision = "low_pushback_tolerance"

    return {
        "decision": decision,
        "signals_seen": signals,
        "messages_scanned": total,
        "ratio": round(ratio, 4),
        "lexicon_hits": dict(lexicon_counter),
        "question_requests": question_requests,
        "thresholds": {"medium_min": 0.02, "high_min": 0.08},
        "method": "lexicon levenshtein<=1 + question_request_phrases",
        "lexicon_version": len(LEXICON),
    }
