from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .analyzer import analyze, detect
from .inventory import default_skill_paths, scan_skills
from .parsers import discover, parse
from .reports import write_reports


DEMO_MESSAGES = [
    {"role": "user", "content": "The browser workflow keeps failing and I repeat the same setup every day."},
    {"role": "user", "content": "I need an agent skill that can validate every download before publishing."},
    {"role": "user", "content": "不是這個，我是說要自動找出缺少的能力並做成產品。"},
    {"role": "assistant", "content": "Error: the requested capability is not installed."},
]


def run_scan(inputs: list[str], skill_paths: list[str], output: str, limit: int) -> int:
    files = discover(inputs)
    messages = [message for path in files for message in parse(path)]
    signals = detect(messages)
    skills = scan_skills(skill_paths)
    opportunities = analyze(signals, skills, limit=limit)
    write_reports(
        Path(output),
        opportunities,
        skills,
        {
            "version": __version__,
            "files_scanned": len(files),
            "messages": len(messages),
            "signals": len(signals),
            "network_requests": 0,
        },
    )
    print(f"Wrote {len(opportunities)} opportunities to {Path(output).resolve()}")
    return 0


def command_scan(args: argparse.Namespace) -> int:
    skill_paths = args.skills or default_skill_paths()
    return run_scan(args.inputs, skill_paths, args.output, args.limit)


def command_inventory(args: argparse.Namespace) -> int:
    records = scan_skills(args.paths or default_skill_paths())
    payload = [{"name": item.name, "description": item.description, "path": item.path} for item in records]
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def command_demo(args: argparse.Namespace) -> int:
    target = Path(args.output) / "demo-session.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps({"messages": DEMO_MESSAGES}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return run_scan([str(target)], [], args.output, 10)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gapforge",
        description="Mine local AI-agent session logs for missing capabilities.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Mine session logs for capability gaps")
    scan.add_argument("inputs", nargs="+", help="Files or directories containing session exports")
    scan.add_argument("--skills", action="append", default=[], help="Skill file or directory; repeatable")
    scan.add_argument("--output", default="gapforge-output")
    scan.add_argument("--limit", type=int, default=20)
    scan.set_defaults(handler=command_scan)

    inventory = subparsers.add_parser("inventory", help="List installed SKILL.md files")
    inventory.add_argument("paths", nargs="*")
    inventory.set_defaults(handler=command_inventory)

    demo = subparsers.add_parser("demo", help="Generate and analyze a safe sample session")
    demo.add_argument("--output", default="gapforge-output")
    demo.set_defaults(handler=command_demo)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
