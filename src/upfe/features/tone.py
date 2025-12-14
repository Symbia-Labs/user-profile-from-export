import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

from ..normalize import strip_diacritics, tokenize_words

LEXICON_PATH = Path(__file__).resolve().parent.parent / "lexicons" / "tone.json"
LEXICON_DATA = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))


def detect(messages: List[Dict[str, str]]) -> Dict:
    user_texts = [m["text"] for m in messages if m.get("role") == "user" and m.get("text")]
    direct_hits = Counter()
    formal_hits = Counter()
    for text in user_texts:
        normalized = strip_diacritics(text.lower())
        tokens = tokenize_words(normalized)
        joined = " ".join(tokens)
        for phrase in LEXICON_DATA["direct"]:
            phrase_norm = strip_diacritics(phrase.lower())
            if phrase_norm.replace(" ", "") in joined.replace(" ", ""):
                direct_hits[phrase] += 1
        for phrase in LEXICON_DATA["formal"]:
            phrase_norm = strip_diacritics(phrase.lower())
            if phrase_norm.replace(" ", "") in joined.replace(" ", ""):
                formal_hits[phrase] += 1

    direct_count = sum(direct_hits.values())
    formal_count = sum(formal_hits.values())
    if direct_count >= formal_count * 2 and direct_count > 0:
        decision = "direct"
    elif formal_count > direct_count and formal_count > 0:
        decision = "formal"
    else:
        decision = "neutral"

    return {
        "decision": decision,
        "direct_hits": dict(direct_hits),
        "formal_hits": dict(formal_hits),
        "signals_seen": direct_count + formal_count,
        "method": "keyword/phrase counts",
        "lexicon_versions": {k: len(v) for k, v in LEXICON_DATA.items()},
        "thresholds": {"direct_vs_formal_ratio": 2},
    }
