from __future__ import annotations

import json
from pathlib import Path

from .models import Opportunity, SkillRecord


def write_reports(
    output: Path,
    opportunities: list[Opportunity],
    skills: list[SkillRecord],
    metadata: dict[str, object],
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    payload = {
        "metadata": metadata,
        "skills": [
            {"name": item.name, "description": item.description, "path": item.path}
            for item in skills
        ],
        "opportunities": [item.as_dict() for item in opportunities],
    }
    (output / "opportunities.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# GapForge capability-gap report",
        "",
        f"- Files scanned: {metadata.get('files_scanned', 0)}",
        f"- Messages extracted: {metadata.get('messages', 0)}",
        f"- Signals found: {metadata.get('signals', 0)}",
        f"- Installed skills inventoried: {len(skills)}",
        "",
        "> Scores are prioritization hints, not proof of demand or guaranteed revenue.",
        "",
    ]
    for item in opportunities:
        lines.extend(
            [
                f"## {item.rank}. {item.label} — {item.score}/100",
                "",
                f"- Occurrences: {item.occurrences} across {item.sources} source(s)",
                f"- Signal mix: {', '.join(f'{k}={v}' for k, v in sorted(item.categories.items()))}",
                f"- Estimated skill coverage: {item.coverage:.0%}",
                f"- Possible existing skills: {', '.join(item.matched_skills) or 'none'}",
                "",
                "Evidence:",
                "",
            ]
        )
        for evidence in item.evidence:
            location = str(evidence["source"])
            if evidence.get("line"):
                location += f":{evidence['line']}"
            lines.append(
                f"- `{evidence['category']}` — {evidence['snippet']} ({location})"
            )
        lines.append("")
    (output / "opportunities.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
