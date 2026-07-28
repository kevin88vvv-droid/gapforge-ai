from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

from .models import Message, source_name


SUPPORTED = {".jsonl", ".json", ".md", ".txt", ".log"}
MAX_FILE_BYTES = 25 * 1024 * 1024


def discover(paths: Iterable[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        path = Path(raw).expanduser()
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            found.append(path)
        elif path.is_dir():
            found.extend(
                item for item in path.rglob("*")
                if item.is_file()
                and item.suffix.lower() in SUPPORTED
                and ".git" not in item.parts
            )
    return sorted(set(found))


def _content_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text") or item.get("content") or item.get("value")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(parts)
    if isinstance(value, dict):
        text = value.get("text") or value.get("content") or value.get("value")
        return _content_text(text)
    return ""


def _walk_json(value: object, source: str, line: int | None = None) -> list[Message]:
    messages: list[Message] = []
    if isinstance(value, list):
        for item in value:
            messages.extend(_walk_json(item, source, line))
        return messages
    if not isinstance(value, dict):
        return messages

    role = str(value.get("role") or "").lower()
    kind = str(value.get("type") or "").lower()
    payload = value.get("payload")
    content = value.get("content")
    if role in {"user", "human", "assistant", "system", "tool"}:
        text = _content_text(content or value.get("message") or value.get("text"))
        if text.strip():
            messages.append(Message(source, role, text.strip(), line))
            return messages
    if kind in {"user_message", "human_message"}:
        text = _content_text(content or value.get("message") or value.get("text"))
        if text.strip():
            messages.append(Message(source, "user", text.strip(), line))
            return messages
    if kind in {"assistant_message", "agent_message"}:
        text = _content_text(content or value.get("message") or value.get("text"))
        if text.strip():
            messages.append(Message(source, "assistant", text.strip(), line))
            return messages
    if isinstance(payload, (dict, list)):
        messages.extend(_walk_json(payload, source, line))
    for key in ("message", "messages", "event", "events", "turn", "turns", "data"):
        nested = value.get(key)
        if isinstance(nested, (dict, list)):
            messages.extend(_walk_json(nested, source, line))
    return messages


def parse(path: Path) -> list[Message]:
    if path.stat().st_size > MAX_FILE_BYTES:
        return []
    source = source_name(path)
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".jsonl":
        messages: list[Message] = []
        for number, raw in enumerate(text.splitlines(), 1):
            try:
                messages.extend(_walk_json(json.loads(raw), source, number))
            except json.JSONDecodeError:
                continue
        return messages
    if suffix == ".json":
        try:
            return _walk_json(json.loads(text), source)
        except json.JSONDecodeError:
            return []

    messages = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        lowered = line.lower()
        role = "unknown"
        for prefix, candidate in (
            ("user:", "user"), ("human:", "user"), ("使用者：", "user"),
            ("assistant:", "assistant"), ("agent:", "assistant"), ("助理：", "assistant"),
        ):
            if lowered.startswith(prefix) or line.startswith(prefix):
                line = line[len(prefix):].strip()
                role = candidate
                break
        messages.append(Message(source, role, line, number))
    return messages
