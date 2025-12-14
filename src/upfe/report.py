from typing import Dict, Optional


def build_report(
    *,
    compression_result: Dict,
    pushback_result: Dict,
    tone_result: Dict,
    format_result: Dict,
    verbosity_result: Dict,
    message_count: int,
    source: str,
    files_source: Optional[str],
    version: str,
) -> str:
    lines = []
    lines.append("# User Profile Derivation (offline)")
    lines.append("")
    lines.append("## Meta")
    lines.append(f"- Version: {version}")
    lines.append(f"- Source: {source}")
    lines.append(f"- Files source: {files_source}")
    lines.append(f"- Message count: {message_count}")
    lines.append("")
    lines.append("## Communication Style Decisions")
    lines.append(f"- Compression pressure: {compression_result['decision']} (ratio {compression_result['ratio']})")
    lines.append(f"- Pushback tolerance: {pushback_result['decision']} (ratio {pushback_result['ratio']})")
    lines.append(f"- Tone: {tone_result['decision']}")
    lines.append("")
    lines.append("## Feature Explanations")
    lines.append(f"- Compression: {compression_result}")
    lines.append(f"- Pushback tolerance: {pushback_result}")
    lines.append(f"- Tone: {tone_result}")
    lines.append(f"- Format bias: {format_result}")
    lines.append(f"- Verbosity: {verbosity_result}")
    lines.append("")
    lines.append("## Lexicon Versions")
    lines.append(f"- Compression lexicon size: {compression_result.get('lexicon_version')}")
    lines.append(f"- Pushback tolerance lexicon size: {pushback_result.get('lexicon_version')}")
    lines.append(f"- Tone lexicons: {tone_result.get('lexicon_versions')}")
    lines.append(f"- Format terms size: {format_result.get('lexicon_version')}")
    lines.append("")
    lines.append("## Thresholds")
    lines.append(f"- Compression: {compression_result.get('thresholds')}")
    lines.append(f"- Pushback tolerance: {pushback_result.get('thresholds')}")
    lines.append(f"- Tone: {tone_result.get('thresholds')}")
    lines.append(f"- Verbosity: {verbosity_result.get('thresholds')}")
    lines.append("")
    lines.append("## Known Failure Modes")
    lines.append("- Idiomatic complaints not in lexicon")
    lines.append("- Sarcasm not detected")
    lines.append("- Rare language usage under threshold")
    lines.append("- Verbosity not used for decisions")
    lines.append("")
    lines.append("## Explicitly Not Inferred")
    lines.append("- No identity, demographics, or preferences beyond observed text patterns")
    lines.append("- No sentiment classification")
    lines.append("- No embeddings or probabilistic models")
    return "\n".join(lines)
