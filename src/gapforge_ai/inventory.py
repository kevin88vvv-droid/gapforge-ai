from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from .models import SkillRecord, source_name
from .text import tokenize


FIELD = re.compile(r"^(name|description):\s*(.*)$", re.M)


def default_skill_paths() -> list[str]:
    home = Path.home()
    candidates = [
        home / ".codex" / "skills",
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ]
    return [str(path) for path in candidates if path.exists()]


def scan_skills(paths: Iterable[str]) -> list[SkillRecord]:
    records: list[SkillRecord] = []
    seen: set[str] = set()
    for raw in paths:
        root = Path(raw).expanduser()
        files = [root] if root.is_file() else list(root.rglob("SKILL.md")) if root.is_dir() else []
        for path in files:
            canonical = source_name(path)
            if canonical in seen:
                continue
            seen.add(canonical)
            text = path.read_text(encoding="utf-8", errors="replace")
            fields = {key: value.strip().strip("\"'") for key, value in FIELD.findall(text[:6000])}
            name = fields.get("name") or path.parent.name
            description = fields.get("description") or ""
            records.append(
                SkillRecord(
                    name=name,
                    description=description,
                    path=canonical,
                    tokens=tokenize(f"{name} {description}"),
                )
            )
    return sorted(records, key=lambda item: item.name.lower())
