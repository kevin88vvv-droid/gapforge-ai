# GapForge AI

Turn local AI-agent session logs into an evidence-based backlog of missing
skills and product opportunities.

GapForge scans Codex, Claude Code, OpenClaw, Cursor, and generic JSONL,
Markdown, JSON, or text exports. It detects recurring requests, corrections,
failures, missing-capability language, and manual workarounds, then compares
those signals with installed `SKILL.md` files.

The Lite edition is local-only and uses no AI API.

## What it produces

- A ranked capability-gap report in Markdown and JSON.
- Evidence counts without copying full private conversations into reports.
- A local inventory of installed skills.
- Coverage estimates showing which requests already have a likely skill.
- Redaction of emails, key-shaped secrets, home paths, and long identifiers.

GapForge does not prove market demand, guarantee revenue, or autonomously
install or publish code. Treat its rankings as product-research evidence that
still needs human review.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

gapforge scan ~/.codex/sessions --output gapforge-output
gapforge scan ./exports --skills ~/.codex/skills --output gapforge-output
gapforge demo --output gapforge-output
```

Open `gapforge-output/opportunities.md` and
`gapforge-output/opportunities.json`.

## Privacy

Input files are read locally. Lite performs no network requests. Reports use
short, redacted evidence snippets and never include environment-variable
values. Review every report before sharing it.

## Pro edition

GapForge AI Pro adds cross-agent source summaries, opt-in GitHub market
validation, starter-skill generation, a product brief, Gumroad-ready copy,
test plans, and a local HTML opportunity dashboard.

[Buy GapForge AI Pro on Gumroad](https://kevinspark7706.gumroad.com/l/gapforge-ai-pro)

## License

The Lite edition is MIT licensed.
