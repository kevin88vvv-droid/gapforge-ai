from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Message:
    source: str
    role: str
    text: str
    line: int | None = None


@dataclass
class Signal:
    source: str
    role: str
    category: str
    text: str
    tokens: list[str]
    line: int | None = None


@dataclass
class SkillRecord:
    name: str
    description: str
    path: str
    tokens: list[str] = field(default_factory=list)


@dataclass
class Opportunity:
    rank: int
    label: str
    score: int
    occurrences: int
    sources: int
    categories: dict[str, int]
    coverage: float
    matched_skills: list[str]
    tokens: list[str]
    evidence: list[dict[str, object]]

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def source_name(path: Path) -> str:
    try:
        return str(path.expanduser().resolve())
    except OSError:
        return str(path)
