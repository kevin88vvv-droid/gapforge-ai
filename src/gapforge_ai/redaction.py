from __future__ import annotations

import re


SECRET_PATTERNS = [
    re.compile(r"\b(?:sk|gsk|ghp|github_pat|xox[baprs])[-_A-Za-z0-9]{12,}\b"),
    re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b"),
]
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
HOME_PATH = re.compile(r"(?:/Users|/home)/[^/\s]+")
LONG_ID = re.compile(r"\b[0-9a-f]{24,}\b", re.I)


def redact(text: str) -> str:
    value = EMAIL.sub("[email]", text)
    value = HOME_PATH.sub("[home]", value)
    value = LONG_ID.sub("[id]", value)
    for pattern in SECRET_PATTERNS:
        value = pattern.sub("[secret]", value)
    return value


def snippet(text: str, limit: int = 220) -> str:
    clean = " ".join(redact(text).split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rstrip() + "…"
