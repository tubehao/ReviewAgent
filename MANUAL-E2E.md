# 手动端到端验证

This is the manual walkthrough an installer runs once to confirm the
skill works end-to-end with an actual LLM. Automated tests cover the
file/structural contracts; this covers the LLM-driven behavior.

## Setup

1. Copy `review-agent/` into `~/.claude/skills/review-agent/` (or your
   Codex skills directory).
2. Make a working copy of the fixture:
   ```bash
   cp -R tests/fixtures/sample-course /tmp/sample-course
   cd /tmp/sample-course
   ```
3. Start a Claude Code session in `/tmp/sample-course`.

## Walkthrough

### Preparation
1. Type `/review-agent prep`. Expect:
   - 扫描到 4 个文件 (大纲 1, 课件 2, 往年题 1)
   - 移动计划表 with `confirm?` gate
2. Confirm. Expect:
   - `chapter-01-*/raw/manifest.md` and `chapter-02-*/raw/manifest.md` created
   - `exams/raw/2023期末.md` created
   - `syllabus.md` at root
   - 2 parallel subagents dispatched, each producing `chapter-XX/outline.md`
3. Open `chapter-01-*/outline.md`. Expect three tiers, source citations.

### Learning
1. Type `learn ch01`. Expect:
   - `plan.md` with `本章在讲什么` + `为什么要学这章` sections
   - 2-3 segments listed with time estimates
2. Confirm "start segment 1". Expect:
   - Segment opener with `这一段在讲什么` + `为什么引入这些概念`
   - `notes/01-*.md` with required structure
3. Ask "卷积和叠加是什么关系？" twice. Expect:
   - On the second ask, an entry appears in `chapter-state.json.implicit_difficulties`.
4. Say "出题". Expect:
   - `quizzes/01-*.md` with 3-5 questions, `<details>` folded answers.

### Summary
1. Edit `outline.md`: delete one `[了解]` line, strike one `[重要]` line with `~~...~~`.
2. Type `summary ch01`. Expect:
   - `summary.md` that mentions the implicit difficulty from learning step 3 as a "你踩过的坑"
   - Deleted line absent; struck line absent
   - 试题 handoff section at the bottom

### Easter eggs
1. Set `state.json.exam_dates["数字信号处理"]` to a date ≤ 7 days out.
2. Run several `learn` interactions. Expect:
   - At most 2 eggs across the session
   - All eggs appear at the end of responses, no decoration
3. Say "少废话". Expect:
   - State updates to `preferences.easter_eggs: false`
   - Reply contains "知道了"

## Pass criteria

All expected outcomes happen as described. No phase fails silently. All
JSON files validate against their schemas (re-run `pytest` after the
walkthrough — `tests/test_schemas.py` will catch malformed writes if
you point its sample at the real files).
