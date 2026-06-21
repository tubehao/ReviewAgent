# review-agent

A Claude Code + Codex compatible skill package that guides users through
preparing, learning, and summarizing course material chapter by chapter.

See `docs/superpowers/specs/2026-06-21-review-agent-design.md` for the design.

## Install

Copy `review-agent/` into one of:
- Claude Code: `~/.claude/skills/review-agent/`
- Codex: `~/.codex/skills/review-agent/` or reference from project `AGENTS.md`

## Develop

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
