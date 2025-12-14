import json
from pathlib import Path
from typing import Dict

REQUIRED = {
    "communication_style": {"compression_pressure", "pushback_tolerance", "tone"},
    "formatting_preferences": {"format_bias", "format_terms"},
    "guardrails": {"compression_ratio", "pushback_tolerance_ratio"},
    "meta": {"source", "message_count", "version"},
}


def validate_user_json(path: Path) -> Dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    missing = {}
    for key, fields in REQUIRED.items():
        if key not in data:
            missing[key] = "section missing"
        else:
            missing_fields = fields - set(data[key].keys())
            if missing_fields:
                missing[key] = sorted(missing_fields)
    return {"valid": not missing, "missing": missing}
