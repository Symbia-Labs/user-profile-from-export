import json
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .normalize import normalize_text


CONVERSATIONS_PATH = Path("personal/conversations/conversations.json")


def _read_json_from_zip(zip_path: Path, member: Path) -> Any:
    with zipfile.ZipFile(zip_path) as zf:
        with zf.open(str(member)) as handle:
            return json.load(handle)


def _read_json_from_dir(base: Path, member: Path) -> Any:
    with open(base / member, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_conversations(export_path: Path) -> List[Dict[str, Any]]:
    export_path = Path(export_path)
    if export_path.is_file() and export_path.suffix == ".zip":
        return _read_json_from_zip(export_path, CONVERSATIONS_PATH)
    return _read_json_from_dir(export_path, CONVERSATIONS_PATH)


def _iter_mapping_messages(mapping: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    for node in mapping.values():
        if not isinstance(node, dict):
            continue
        msg = node.get("message")
        if msg:
            yield msg


def _content_to_text(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, dict) and content.get("parts"):
        return normalize_text(" ".join(str(p) for p in content.get("parts") or []))
    if isinstance(content, list):
        return normalize_text(" ".join(str(p) for p in content))
    return normalize_text(str(content))


def extract_messages(conversations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    extracted: List[Dict[str, Any]] = []
    for convo in conversations:
        mapping = convo.get("mapping") or {}
        for msg in _iter_mapping_messages(mapping):
            role = (msg.get("author") or {}).get("role") or "unknown"
            text = _content_to_text(msg.get("content"))
            extracted.append(
                {
                    "role": role,
                    "text": text,
                    "create_time": msg.get("create_time") or convo.get("create_time") or 0,
                }
            )
    extracted.sort(key=lambda m: (m["create_time"], m["role"], m["text"]))
    return extracted


def load_file_extensions(files_export: Path) -> List[str]:
    if not files_export:
        return []
    files_export = Path(files_export)
    exts: List[str] = []
    if files_export.is_file() and files_export.suffix == ".zip":
        with zipfile.ZipFile(files_export) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                exts.append(Path(info.filename).suffix.lower())
    else:
        for path in files_export.rglob("*"):
            if path.is_file():
                exts.append(path.suffix.lower())
    return exts
