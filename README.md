# review-agent

A Claude Code + Codex compatible skill package that guides users through
preparing, learning, and summarizing course material chapter by chapter.

See `docs/superpowers/specs/2026-06-21-review-agent-design.md` for the design.

## Install

Copy `review-agent/` into one of:
- Claude Code: `~/.claude/skills/review-agent/`
- Codex: `~/.codex/skills/review-agent/` or reference from project `AGENTS.md`

Then in any course directory, run `/review-agent` or just say "开始复习".

## Layout

```
review-agent/           # shippable skill package
├── SKILL.md            # router + onboarding (< 100 lines)
├── references/         # phase flows, easter eggs, schema doc
├── schemas/            # JSON schemas for state files
└── assets/             # outline.md template

tests/                  # dev only
docs/superpowers/       # spec + plan
```

## Develop

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -v
```

See `MANUAL-E2E.md` for the manual LLM-driven end-to-end walkthrough.
