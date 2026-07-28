import json
from pathlib import Path

from gapforge_ai.analyzer import analyze, detect
from gapforge_ai.inventory import scan_skills
from gapforge_ai.models import Signal
from gapforge_ai.parsers import parse
from gapforge_ai.redaction import redact


def test_json_session_and_gap_detection(tmp_path: Path) -> None:
    session = tmp_path / "session.json"
    session.write_text(
        json.dumps(
            {
                "messages": [
                    {"role": "user", "content": "I need a missing video validation skill."},
                    {"role": "user", "content": "The video validation workflow failed again."},
                ]
            }
        ),
        encoding="utf-8",
    )
    signals = detect(parse(session))
    opportunities = analyze(signals, [], limit=5)
    assert signals
    assert opportunities
    assert opportunities[0].score > 0


def test_skill_inventory(tmp_path: Path) -> None:
    skill = tmp_path / "video-validator" / "SKILL.md"
    skill.parent.mkdir()
    skill.write_text(
        "---\nname: video-validator\ndescription: Validate failed video outputs and media quality.\n---\n",
        encoding="utf-8",
    )
    records = scan_skills([str(tmp_path)])
    assert records[0].name == "video-validator"


def test_redacts_private_values() -> None:
    text = "person@example.com /Users/private/project sk-abcdefghijklmnop"
    clean = redact(text)
    assert "person@example.com" not in clean
    assert "/Users/private" not in clean
    assert "sk-abcdefghijklmnop" not in clean


def test_large_signal_set_is_clustered() -> None:
    signals = [
        Signal(
            source=f"session-{index % 25}",
            role="user",
            category="failure",
            text=f"video workflow failed {index}",
            tokens=["video", "workflow", "failed", str(index % 7)],
        )
        for index in range(2000)
    ]
    opportunities = analyze(signals, [], limit=10)
    assert opportunities
    assert opportunities[0].occurrences > 100


def test_internal_codex_wrappers_are_ignored() -> None:
    from gapforge_ai.models import Message

    messages = [
        Message(
            source="internal.jsonl",
            role="user",
            text="The following is the Codex agent history whose request action you are assessing. Error failed.",
        ),
        Message(
            source="real.jsonl",
            role="user",
            text="My video workflow failed and needs automation.",
        ),
    ]
    signals = detect(messages)
    assert signals
    assert all(signal.source == "real.jsonl" for signal in signals)
