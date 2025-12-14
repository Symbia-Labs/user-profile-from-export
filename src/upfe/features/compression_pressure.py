import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

from ..normalize import strip_diacritics, tokenize_words

LEXICON_PATH = Path(__file__).resolve().parent.parent / "lexicons" / "compression.json"

# Load lexicon from JSON (deterministic)
LEXICON = set(json.loads(LEXICON_PATH.read_text(encoding="utf-8")))

PHRASES = [
    "too long",
    "make it shorter",
    "keep it short",
    "less detail",
    "no fluff",
    "no preamble",
    "stop repeating",
    "short version",
    "cut it down",
    "more concise",
    "mas corto",
    "muy largo",
    "demasiado largo",
    "sin rodeos",
]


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


def _phrase_hits(text: str) -> int:
    hits = 0
    for phrase in PHRASES:
        if phrase == "too long":
            if (" too long " in text) or text.endswith("too long") or text.startswith("too long "):
                # avoid "long-term"
                if "long-term" not in text:
                    hits += 1
            continue
        if phrase in text:
            hits += 1
    return hits


def _lexicon_hits(tokens: List[str]) -> Tuple[int, Counter]:
    hits = 0
    counter = Counter()
    for token in tokens:
        for target in LEXICON:
            if levenshtein(token, target) <= 1:
                hits += 1
                counter[target] += 1
                break
    return hits, counter


def detect(messages: List[Dict[str, str]]) -> Dict:
    user_texts = [m["text"] for m in messages if m.get("role") == "user" and m.get("text")]
    signals = 0
    lexicon_counter = Counter()
    for text in user_texts:
        normalized = strip_diacritics(text.lower())
        signals += _phrase_hits(normalized)
        token_hits, hit_counts = _lexicon_hits(tokenize_words(normalized))
        signals += token_hits
        lexicon_counter.update(hit_counts)

    total = len(user_texts)
    denom = max(total, 6)  # dampen small-sample noise deterministically
    ratio = signals / denom if denom else 0.0
    if ratio >= 0.15:
        decision = "high_compression_pressure"
    elif ratio >= 0.05:
        decision = "medium_compression_pressure"
    else:
        decision = "low_compression_pressure"

    return {
        "decision": decision,
        "signals_seen": signals,
        "messages_scanned": total,
        "ratio": round(ratio, 4),
        "lexicon_hits": dict(lexicon_counter),
        "thresholds": {"medium_min": 0.05, "high_min": 0.15},
        "method": "phrase_scan + levenshtein<=1 on compression lexicon",
        "lexicon_version": len(LEXICON),
    }
