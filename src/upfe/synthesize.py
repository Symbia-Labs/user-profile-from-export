import json
from pathlib import Path
from typing import Dict, Optional

from . import ingest
from .features import compression_pressure, format_bias, pushback_tolerance, tone, verbosity
from .report import build_report

VERSION = "offline_v1"


def run_pipeline(conversations_path: Path, files_path: Optional[Path], output_dir: Path) -> Dict:
    conversations = ingest.load_conversations(Path(conversations_path))
    messages = ingest.extract_messages(conversations)
    attachments = ingest.load_file_extensions(Path(files_path)) if files_path else []

    compression_result = compression_pressure.detect(messages)
    pushback_result = pushback_tolerance.detect(messages)
    tone_result = tone.detect(messages)
    format_result = format_bias.detect(messages, attachments_exts=attachments)
    verbosity_result = verbosity.measure(messages)

    communication_style = {
        "compression_pressure": _map_level(compression_result["decision"]),
        "pushback_tolerance": _map_level(pushback_result["decision"]),
        "tone": tone_result["decision"],
    }

    formatting_preferences = {
        "format_bias": format_result["decision"],
        "format_terms": format_result.get("top_format_terms", []),
    }

    guardrails = {
        "compression_ratio": round(compression_result["ratio"], 4),
        "pushback_tolerance_ratio": round(pushback_result["ratio"], 4),
    }

    profile = {
        "communication_style": communication_style,
        "formatting_preferences": formatting_preferences,
        "guardrails": guardrails,
        "meta": {
            "source": "openai_export",
            "message_count": len(messages),
            "version": VERSION,
        },
    }

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(output_dir / "user.json", "w", encoding="utf-8") as handle:
        json.dump(profile, handle, indent=2, sort_keys=True)

    report = build_report(
        compression_result=compression_result,
        pushback_result=pushback_result,
        tone_result=tone_result,
        format_result=format_result,
        verbosity_result=verbosity_result,
        message_count=len(messages),
        source=str(conversations_path),
        files_source=str(files_path) if files_path else None,
        version=VERSION,
    )
    (output_dir / "profile_report.md").write_text(report, encoding="utf-8")

    return profile


def _map_level(decision: str) -> str:
    if "high" in decision:
        return "high"
    if "medium" in decision:
        return "medium"
    return "low"
