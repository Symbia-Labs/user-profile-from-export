import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

from ..normalize import tokenize_words

LEXICON_PATH = Path(__file__).resolve().parent.parent / "lexicons" / "formats.json"
LEXICON_DATA = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))


def detect(messages: List[Dict[str, str]], attachments_exts: List[str]) -> Dict:
    keyword_hits = Counter()
    code_fence_hits = 0
    user_texts = [m["text"] for m in messages if m.get("role") == "user" and m.get("text")]
    for text in user_texts:
        tokens = tokenize_words(text)
        lowered = " ".join(tokens)
        for term in LEXICON_DATA["format_terms"]:
            term_norm = term.replace(" ", "")
            if term_norm in lowered.replace(" ", ""):
                keyword_hits[term] += 1
        for fence in LEXICON_DATA["code_fence_markers"]:
            if fence in text:
                code_fence_hits += 1

    attachment_counter = Counter()
    for ext in attachments_exts or []:
        attachment_counter[ext or ""] += 1

    signals = sum(keyword_hits.values()) + code_fence_hits + sum(attachment_counter.values())
    decision = "format_requests_observed" if signals > 0 else "no_format_preference"

    top_formats = keyword_hits.most_common(5)
    top_exts = attachment_counter.most_common(5)

    return {
        "decision": decision,
        "signals_seen": signals,
        "keyword_hits": dict(keyword_hits),
        "code_fence_hits": code_fence_hits,
        "attachment_exts": top_exts,
        "method": "keyword counts + code fences + attachment ext frequency",
        "lexicon_version": len(LEXICON_DATA["format_terms"]),
        "top_format_terms": top_formats,
    }
