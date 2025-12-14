from typing import Dict, List

from ..normalize import median, percentile, tokenize_words


def measure(messages: List[Dict[str, str]]) -> Dict:
    user_tokens = [len(tokenize_words(m["text"])) for m in messages if m.get("role") == "user" and m.get("text")]
    if not user_tokens:
        return explain({"decision": "unknown", "tokens": [], "median": 0, "p95": 0})

    med = median(user_tokens)
    p95 = percentile(user_tokens, 0.95)
    decision = "balanced"
    if med <= 12:
        decision = "brief"
    elif med >= 35:
        decision = "verbose"
    return explain({"decision": decision, "tokens": user_tokens, "median": med, "p95": p95})


def explain(feature_result: Dict) -> Dict:
    tokens = feature_result.get("tokens", [])
    return {
        "signals_seen": len(tokens),
        "median_tokens": round(feature_result.get("median", 0), 2),
        "p95_tokens": round(feature_result.get("p95", 0), 2),
        "method": "token_count_median+p95",
        "thresholds": {"brevity_max": 12, "verbose_min": 35},
        "decision": feature_result.get("decision", "unknown"),
        "token_unit": "word_token",
        "tokenizer_id": "upfe.normalize.tokenize_words",
        "role_scope": "user",
    }
