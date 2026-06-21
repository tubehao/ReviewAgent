# 复习 Agent MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Claude Code + Codex compatible skill package (`review-agent/`) that guides users through preparing, learning, and summarizing a course chapter using their raw study materials, with a stub for the future exam phase.

**Architecture:** Main `SKILL.md` is a short router (< 100 lines) that reads `state.json`, parses user intent, and loads one of four phase reference docs (`phase-prep.md` / `phase-learn.md` / `phase-summary.md` / `phase-exam.md`) on demand. State persists to JSON files validated against schemas. Easter eggs hooked into responses via a templated pool with built-in + user-defined triggers.

**Tech Stack:**
- Skill content: pure Markdown (LLM-consumed)
- Schemas: JSON Schema draft 2020-12
- Tests: Python 3.11+, pytest, jsonschema, PyYAML
- No runtime dependency for end users — the skill is markdown-only at install time

## Global Constraints

- Skill package directory name: `review-agent/`
- `SKILL.md` ≤ 100 lines
- All phase reference docs live in `review-agent/references/`
- JSON schemas live in `review-agent/schemas/`
- Assets (templates) live in `review-agent/assets/`
- Easter egg content: built-in pool in `references/easter-eggs.md`, user-defined in `<course-root>/.review-agent/easter-eggs.user.md`
- Output language: adaptive to source material language (not hardcoded zh/en)
- File-move operations require explicit user confirmation; snapshot written before execution
- Single-segment note file ≤ 400 lines
- Every note's core term must have "为什么需要它" and "直觉" lines
- Easter eggs render at response END, max 2 per session, ~30% trigger rate when rule fires
- Phase exam.md in MVP is a stub that prints "试题阶段正在开发中"
- Tests run with `pytest` from project root; all tests must pass before each commit
- Commit message style: `<type>: <subject>` where type ∈ {feat, test, docs, chore}, subject in Chinese OR English consistently

## File Structure

**Shippable skill package** (`review-agent/`):
- `SKILL.md` — router, onboarding, intent parsing, ≤ 100 lines
- `references/phase-prep.md` — preparation phase 4-step flow
- `references/phase-learn.md` — learning phase 5-step flow
- `references/phase-summary.md` — summary phase 4-step flow
- `references/phase-exam.md` — MVP stub
- `references/easter-eggs.md` — trigger rules + built-in pool (YAML in fenced block)
- `references/state-schema.md` — human-readable schema description, links to JSON
- `schemas/state.schema.json` — JSON Schema for `state.json`
- `schemas/chapter-state.schema.json` — JSON Schema for `chapter-state.json`
- `schemas/src-index.schema.json` — JSON Schema for `src-index.json`
- `assets/outline-template.md` — initial template for `outline.md`

**Dev/test artifacts** (not shipped):
- `tests/fixtures/sample-course/src/` — tiny 3-file sample course for E2E checks
- `tests/test_schemas.py` — schema validation tests
- `tests/test_skill_structure.py` — markdown structural tests
- `tests/test_easter_eggs.py` — easter-egg pool tests
- `tests/test_acceptance.py` — documented E2E scenarios (assertions on expected file outputs after manual run)
- `pyproject.toml` — pytest + jsonschema + pyyaml
- `README.md` — install instructions + dev setup

---

### Task 1: Scaffold project + dev tooling

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `.gitignore`
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`

**Interfaces:**
- Consumes: (none)
- Produces: `tests/conftest.py` exposes fixture `skill_root` (Path to `review-agent/`) and `repo_root` (Path to project root)

- [ ] **Step 1: Write `pyproject.toml`**

```toml
[project]
name = "review-agent"
version = "0.1.0"
description = "Claude Code + Codex skill package guiding chapter-by-chapter course review"
requires-python = ">=3.11"

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "jsonschema>=4.21",
    "pyyaml>=6.0",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 2: Write `.gitignore`**

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
.DS_Store
```

- [ ] **Step 3: Write `tests/conftest.py`**

```python
from pathlib import Path
import pytest


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def skill_root(repo_root: Path) -> Path:
    return repo_root / "review-agent"
```

- [ ] **Step 4: Create empty `tests/__init__.py`**

```python
```

- [ ] **Step 5: Write `README.md`**

```markdown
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
```

- [ ] **Step 6: Verify pytest discovers an empty suite**

Run: `python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]" && pytest`
Expected: `collected 0 items` and exit code 5 (no tests yet) — this confirms tooling installs.

- [ ] **Step 7: Commit**

```bash
git add pyproject.toml README.md .gitignore tests/
git commit -m "chore: 项目脚手架 + pytest 工具链"
```

---

### Task 2: JSON schemas for state files

**Files:**
- Create: `review-agent/schemas/state.schema.json`
- Create: `review-agent/schemas/chapter-state.schema.json`
- Create: `review-agent/schemas/src-index.schema.json`
- Create: `tests/test_schemas.py`

**Interfaces:**
- Consumes: `skill_root` fixture from `tests/conftest.py`
- Produces:
  - `state.schema.json` defines: `version`, `course_root`, `current_chapter`, `current_phase`, `current_segment`, `last_action`, `last_updated`, `preferences{easter_eggs, verbosity}`, `chapters[]`, `exam_dates{}`
  - `chapter-state.schema.json` defines: `phase`, `outline_baseline{hash, lines[]}`, `implicit_difficulties[]`, `wrong_questions[]`, `completed_segments[]`, `easter_eggs_fired[]`, `outline_edits[]`
  - `src-index.schema.json` defines per-file entries with `path`, `type`, `size`, `hash`, `status`, plus a `moves[]` log

- [ ] **Step 1: Write the failing test**

```python
# tests/test_schemas.py
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator


SCHEMA_NAMES = [
    "state.schema.json",
    "chapter-state.schema.json",
    "src-index.schema.json",
]


@pytest.mark.parametrize("name", SCHEMA_NAMES)
def test_schema_is_valid_draft_2020_12(skill_root: Path, name: str):
    schema = json.loads((skill_root / "schemas" / name).read_text())
    Draft202012Validator.check_schema(schema)


def test_state_schema_accepts_minimal_valid(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "state.schema.json").read_text())
    sample = {
        "version": 1,
        "course_root": "/tmp/course",
        "current_phase": "prep",
        "preferences": {"easter_eggs": True, "verbosity": "normal"},
        "chapters": [],
        "exam_dates": {},
    }
    Draft202012Validator(schema).validate(sample)


def test_state_schema_rejects_unknown_phase(skill_root: Path):
    from jsonschema import ValidationError
    schema = json.loads((skill_root / "schemas" / "state.schema.json").read_text())
    bad = {
        "version": 1,
        "course_root": "/tmp/course",
        "current_phase": "bogus",
        "preferences": {"easter_eggs": True, "verbosity": "normal"},
        "chapters": [],
        "exam_dates": {},
    }
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(bad)


def test_chapter_state_schema_accepts_minimal(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "chapter-state.schema.json").read_text())
    sample = {
        "phase": "prep-done",
        "outline_baseline": {"hash": "abc123", "lines": ["[重点] foo"]},
        "implicit_difficulties": [],
        "wrong_questions": [],
        "completed_segments": [],
        "easter_eggs_fired": [],
        "outline_edits": [],
    }
    Draft202012Validator(schema).validate(sample)


def test_src_index_schema_accepts_minimal(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "src-index.schema.json").read_text())
    sample = {
        "files": [
            {
                "path": "src/讲义.pdf",
                "type": "课件",
                "size": 1234,
                "hash": "deadbeef",
                "status": "pending",
            }
        ],
        "moves": [],
    }
    Draft202012Validator(schema).validate(sample)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_schemas.py -v`
Expected: FAIL — schema files do not exist yet.

- [ ] **Step 3: Write `review-agent/schemas/state.schema.json`**

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://review-agent/schemas/state.schema.json",
  "title": "Review Agent Global State",
  "type": "object",
  "required": ["version", "course_root", "current_phase", "preferences", "chapters", "exam_dates"],
  "additionalProperties": false,
  "properties": {
    "version": {"const": 1},
    "course_root": {"type": "string"},
    "current_chapter": {"type": "string"},
    "current_phase": {"enum": ["onboarding", "prep", "learn", "summary", "exam", "idle"]},
    "current_segment": {"type": "integer", "minimum": 0},
    "last_action": {"type": "string"},
    "last_updated": {"type": "string", "format": "date-time"},
    "preferences": {
      "type": "object",
      "required": ["easter_eggs", "verbosity"],
      "additionalProperties": false,
      "properties": {
        "easter_eggs": {"type": "boolean"},
        "verbosity": {"enum": ["high", "normal", "low"]}
      }
    },
    "chapters": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["id", "title"],
        "additionalProperties": false,
        "properties": {
          "id": {"type": "string"},
          "title": {"type": "string"},
          "source": {"enum": ["outline", "filename", "llm"]},
          "phase": {"enum": ["prep-done", "learn", "summary-done"]},
          "completion": {"type": "number", "minimum": 0, "maximum": 1}
        }
      }
    },
    "exam_dates": {
      "type": "object",
      "additionalProperties": {"type": "string", "format": "date"}
    }
  }
}
```

- [ ] **Step 4: Write `review-agent/schemas/chapter-state.schema.json`**

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://review-agent/schemas/chapter-state.schema.json",
  "title": "Per-Chapter State",
  "type": "object",
  "required": ["phase", "outline_baseline", "implicit_difficulties", "wrong_questions", "completed_segments", "easter_eggs_fired", "outline_edits"],
  "additionalProperties": false,
  "properties": {
    "phase": {"enum": ["prep-done", "learn", "summary-done"]},
    "outline_baseline": {
      "type": "object",
      "required": ["hash", "lines"],
      "additionalProperties": false,
      "properties": {
        "hash": {"type": "string"},
        "lines": {"type": "array", "items": {"type": "string"}}
      }
    },
    "implicit_difficulties": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["concept", "signal", "segment", "ts"],
        "additionalProperties": false,
        "properties": {
          "concept": {"type": "string"},
          "signal": {"type": "string"},
          "segment": {"type": "integer"},
          "ts": {"type": "string", "format": "date-time"}
        }
      }
    },
    "wrong_questions": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["segment", "q_ref", "user_answer", "correct"],
        "additionalProperties": false,
        "properties": {
          "segment": {"type": "integer"},
          "q_ref": {"type": "string"},
          "user_answer": {"type": "string"},
          "correct": {"type": "boolean"}
        }
      }
    },
    "completed_segments": {"type": "array", "items": {"type": "integer"}},
    "easter_eggs_fired": {"type": "array", "items": {"type": "string"}},
    "outline_edits": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["line", "op", "ts"],
        "additionalProperties": false,
        "properties": {
          "line": {"type": "string"},
          "op": {"enum": ["deleted", "struck", "added"]},
          "ts": {"type": "string", "format": "date-time"}
        }
      }
    }
  }
}
```

- [ ] **Step 5: Write `review-agent/schemas/src-index.schema.json`**

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://review-agent/schemas/src-index.schema.json",
  "title": "Source Material Index",
  "type": "object",
  "required": ["files", "moves"],
  "additionalProperties": false,
  "properties": {
    "files": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["path", "type", "size", "hash", "status"],
        "additionalProperties": false,
        "properties": {
          "path": {"type": "string"},
          "type": {"enum": ["课件", "讲稿", "转录", "往年题", "大纲", "未知"]},
          "size": {"type": "integer", "minimum": 0},
          "hash": {"type": "string"},
          "status": {"enum": ["pending", "moved", "unclassified"]},
          "target": {"type": "string"}
        }
      }
    },
    "moves": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["from", "to", "ts"],
        "additionalProperties": false,
        "properties": {
          "from": {"type": "string"},
          "to": {"type": "string"},
          "ts": {"type": "string", "format": "date-time"}
        }
      }
    }
  }
}
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `pytest tests/test_schemas.py -v`
Expected: PASS — 6 tests passing.

- [ ] **Step 7: Commit**

```bash
git add review-agent/schemas/ tests/test_schemas.py
git commit -m "feat: state.json / chapter-state.json / src-index.json 的 JSON schemas + 校验测试"
```

---

### Task 3: outline template asset

**Files:**
- Create: `review-agent/assets/outline-template.md`
- Create: `tests/test_outline_template.py`

**Interfaces:**
- Consumes: `skill_root` fixture
- Produces: A Markdown template defining the three-tier format `[重点]` / `[重要]` / `[了解]`, with one example per tier and a header comment block telling the LLM how to fill it

- [ ] **Step 1: Write the failing test**

```python
# tests/test_outline_template.py
from pathlib import Path


def test_outline_template_exists_and_declares_tiers(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    assert "[重点]" in text
    assert "[重要]" in text
    assert "[了解]" in text


def test_outline_template_explains_user_editing_convention(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    assert "删除" in text
    assert "~~" in text  # strikethrough convention
    assert "来源" in text  # source citation requirement


def test_outline_template_shows_format_example(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    # Must contain at least one fully-formed example line
    assert "—" in text  # the em-dash used in the line format
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_outline_template.py -v`
Expected: FAIL — file does not exist.

- [ ] **Step 3: Write `review-agent/assets/outline-template.md`**

```markdown
<!--
本文件由 review-agent 在准备阶段为每个章节生成一份副本到
chapter-XX/outline.md。用户可以直接编辑该副本：

- 删除一整行 = 我已掌握这个知识点
- 在行前后加 ~~...~~ = 跳过/不学
- 自己加新行 = 主动标注的重点（agent 总结时会给高权重）

每条格式：
[重点|重要|了解] <知识点名称> — <一句话说明> — 来源：<相对路径或 §章节号>
-->

# 第 N 章 重点清单

## [重点] 必须吃透的知识点
- [重点] 示例知识点 — 它解决的核心问题是什么 — 来源：raw/slides/讲义w3.pdf §2.3

## [重要] 应该掌握的知识点
- [重要] 示例知识点 — 一句话说明 — 来源：raw/slides/讲义w3.pdf §3.1

## [了解] 知道有这回事即可
- [了解] 示例知识点 — 一句话说明 — 来源：raw/slides/讲义w3.pdf §1
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_outline_template.py -v`
Expected: PASS — 3 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/assets/outline-template.md tests/test_outline_template.py
git commit -m "feat: outline.md 初始模板 + 模板结构测试"
```

---

### Task 4: easter-eggs reference (rules + built-in pool)

**Files:**
- Create: `review-agent/references/easter-eggs.md`
- Create: `tests/test_easter_eggs.py`

**Interfaces:**
- Consumes: `skill_root` fixture
- Produces:
  - Markdown narrative explaining triggers, rendering rules, and the on/off switch
  - One fenced YAML block keyed `pool:` with sub-keys `short:` (list of one-line strings) and `long:` (list of multi-line strings) — this is parseable by tests and by the LLM at runtime

- [ ] **Step 1: Write the failing test**

```python
# tests/test_easter_eggs.py
import re
from pathlib import Path

import yaml


def _extract_yaml_block(text: str) -> dict:
    m = re.search(r"```yaml\n(.*?)```", text, re.DOTALL)
    assert m, "no fenced yaml block found in easter-eggs.md"
    return yaml.safe_load(m.group(1))


def test_easter_eggs_has_pool_with_short_and_long(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    assert "pool" in data
    assert "short" in data["pool"]
    assert "long" in data["pool"]


def test_short_pool_entries_are_short(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    for entry in data["pool"]["short"]:
        assert "\n" not in entry, f"short entry should be single line: {entry!r}"
        assert len(entry) <= 60, f"short entry too long: {entry!r}"


def test_required_built_in_short_entries_present(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    required = ["一章没看。", "热带风味。"]
    for r in required:
        assert r in data["pool"]["short"], f"missing required entry: {r}"


def test_long_pool_contains_ball_meme(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    joined = "\n".join(data["pool"]["long"])
    assert "一边看球" in joined
    assert "良性循环" in joined


def test_rules_document_render_position_and_caps(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    # Must call out: end-of-response, 2/session cap, ~30% trigger, user pool merge
    assert "响应末尾" in text or "末尾" in text
    assert "session" in text.lower() or "会话" in text
    assert "easter-eggs.user.md" in text
    assert "少废话" in text  # implicit off-signal
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_easter_eggs.py -v`
Expected: FAIL — file does not exist.

- [ ] **Step 3: Write `review-agent/references/easter-eggs.md`**

````markdown
# Easter Eggs — Trigger Rules & Pool

This file is loaded on demand by `SKILL.md` at the end of phase responses
(see phase-learn.md, phase-summary.md). It is also the canonical source
for the built-in egg pool.

## When to trigger

The **only built-in trigger** in MVP is the **考试破防周 (exam panic week)**
condition: the user has mentioned an exam date for any subject
(recorded in `state.json.exam_dates`) AND the exam is ≤ 7 days from now.

Outside that window, only user-defined triggers in
`<course-root>/.review-agent/easter-eggs.user.md` apply.

## How to render

1. Check `state.preferences.easter_eggs`. If `false`, stop.
2. Check session counter (read from `state.json.last_action` history or
   in-memory): if already fired ≥ 2 times this session, stop.
3. Roll a ~30% chance. If it fails, stop.
4. Otherwise sample one entry — 80% from `pool.short`, 20% from `pool.long`.
5. Merge with user pool from `<course-root>/.review-agent/easter-eggs.user.md`
   (if it exists). User entries and built-in entries are mixed uniformly,
   no priority. Long entries from either source count toward the same
   "1 long per session" cap.
6. Append to the response **at the very end**, after an empty line.
   No emoji, no quote prefix, no "顺便说一句". Just dump it raw.
7. Record the entry text in `chapter-state.json.easter_eggs_fired` to
   avoid repeating the same one in the same session.

## On/off signals

- `preferences.easter_eggs = true` → enabled (default)
- `preferences.easter_eggs = false` → disabled
- User says "少废话" or "别贫" → set to `false` and reply "知道了"
- User says "再来一句" or "不够" → next response forces a trigger
  (probability = 1.0 for next response only)

## Pool

```yaml
pool:
  short:
    - 一章没看。
    - 我草。怎么nm上个大学这么多事儿？
    - 热带风味。
    - 这腻，这不好吃这东西。
    - 你要是想考个80多分，85以上，那你都得冲着100分复习。
  long:
    - |
      因为我发现，一边看球，一边看书，效率挺高的。
      一直看球吧，看着看着就困了，没劲。
      看着一会儿半天进不了球，0比0，两边在那捣。也没意思。
      你看着没意思吧，看两眼书。
      看书看两眼，书也没意思...看不懂。再看个球。
      这就是良性循环。
```

## User pool format

Users write `<course-root>/.review-agent/easter-eggs.user.md` with the
same YAML structure under a `pool:` key. Example:

```yaml
pool:
  short:
    - 自定义内梗
  long: []
```
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_easter_eggs.py -v`
Expected: PASS — 5 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/easter-eggs.md tests/test_easter_eggs.py
git commit -m "feat: 彩蛋触发规则 + 内置文案池 + 池结构测试"
```

---

### Task 5: state-schema.md human-readable doc

**Files:**
- Create: `review-agent/references/state-schema.md`
- Create: `tests/test_state_schema_doc.py`

**Interfaces:**
- Consumes: schemas from Task 2
- Produces: A reference Markdown that the LLM reads when it needs to mutate state. Must describe all three files (`state.json`, `chapter-state.json`, `src-index.json`), point to the JSON schema files, and give one fully-worked example for each.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_state_schema_doc.py
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator


def _extract_json_blocks(text: str) -> list[dict]:
    return [json.loads(m) for m in re.findall(r"```json\n(.*?)```", text, re.DOTALL)]


def test_state_schema_doc_links_all_three_schemas(skill_root: Path):
    text = (skill_root / "references" / "state-schema.md").read_text()
    assert "state.schema.json" in text
    assert "chapter-state.schema.json" in text
    assert "src-index.schema.json" in text


def test_state_schema_doc_examples_validate(skill_root: Path):
    text = (skill_root / "references" / "state-schema.md").read_text()
    blocks = _extract_json_blocks(text)
    # Expect at least 3 examples (one per file)
    assert len(blocks) >= 3
    schemas = {
        name: json.loads((skill_root / "schemas" / name).read_text())
        for name in ["state.schema.json", "chapter-state.schema.json", "src-index.schema.json"]
    }
    # Match each example against the schema whose top-level required keys it satisfies
    matched = {name: False for name in schemas}
    for block in blocks:
        for name, schema in schemas.items():
            try:
                Draft202012Validator(schema).validate(block)
                matched[name] = True
                break
            except Exception:
                continue
    assert all(matched.values()), f"unmatched schemas: {matched}"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_state_schema_doc.py -v`
Expected: FAIL — file does not exist.

- [ ] **Step 3: Write `review-agent/references/state-schema.md`**

````markdown
# State Files Reference

The review-agent persists all session state to JSON files. Three schemas
govern these:

| File | Location | Schema |
|------|----------|--------|
| Global state | `<course-root>/.review-agent/state.json` | `schemas/state.schema.json` |
| Per-chapter state | `<course-root>/chapter-XX/chapter-state.json` | `schemas/chapter-state.schema.json` |
| Source index | `<course-root>/.review-agent/src-index.json` | `schemas/src-index.schema.json` |

Before writing any state file, validate against its schema. If validation
fails, do not write — surface the violation to the user.

## state.json

Tracks where the user is in the overall flow.

```json
{
  "version": 1,
  "course_root": "/Users/me/courses/dsp",
  "current_chapter": "chapter-02-z-transform",
  "current_phase": "learn",
  "current_segment": 2,
  "last_action": "completed-segment-1",
  "last_updated": "2026-06-21T20:36:00Z",
  "preferences": {
    "easter_eggs": true,
    "verbosity": "normal"
  },
  "chapters": [
    {"id": "chapter-01-signals", "title": "信号与系统", "source": "outline", "phase": "summary-done", "completion": 1.0},
    {"id": "chapter-02-z-transform", "title": "Z 变换", "source": "outline", "phase": "learn", "completion": 0.4}
  ],
  "exam_dates": {
    "数字信号处理": "2026-06-25"
  }
}
```

## chapter-state.json

Per-chapter detail. `outline_baseline` is captured right after prep
generates `outline.md` and is used during summary to diff user edits.

```json
{
  "phase": "learn",
  "outline_baseline": {
    "hash": "9f3b2a",
    "lines": [
      "[重点] Z 变换定义 — 把离散序列映射到复频域 — 来源：raw/slides/w3.pdf §1",
      "[重要] 收敛域 — 决定 Z 变换在哪些 z 上有意义 — 来源：raw/slides/w3.pdf §2"
    ]
  },
  "implicit_difficulties": [
    {"concept": "收敛域", "signal": "asked 3 follow-ups", "segment": 1, "ts": "2026-06-21T21:10:00Z"}
  ],
  "wrong_questions": [
    {"segment": 1, "q_ref": "quizzes/01-定义.md#Q2", "user_answer": "整个复平面", "correct": false}
  ],
  "completed_segments": [1],
  "easter_eggs_fired": ["一章没看。"],
  "outline_edits": [
    {"line": "[了解] Z 变换历史 — Laplace 离散化 — 来源：§0", "op": "deleted", "ts": "2026-06-21T20:50:00Z"}
  ]
}
```

## src-index.json

Records every file scanned in `src/` and every move executed.

```json
{
  "files": [
    {
      "path": "src/讲义w3.pdf",
      "type": "课件",
      "size": 1248576,
      "hash": "deadbeef",
      "status": "moved",
      "target": "chapter-02-z-transform/raw/slides/讲义w3.pdf"
    }
  ],
  "moves": [
    {"from": "src/讲义w3.pdf", "to": "chapter-02-z-transform/raw/slides/讲义w3.pdf", "ts": "2026-06-21T19:45:00Z"}
  ]
}
```

## Mutation rules

- Always read the existing file first, mutate in-memory, then write back atomically.
- `state.last_updated` must be set to current UTC ISO-8601 on every write.
- For new chapters, append to `state.chapters` and initialize a fresh
  `chapter-state.json` with empty arrays.
- Never delete an entry from `src-index.json` — use `status: "unclassified"`
  or add a reverse entry to `moves[]`.
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_state_schema_doc.py -v`
Expected: PASS — 2 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/state-schema.md tests/test_state_schema_doc.py
git commit -m "docs: state.json/chapter-state.json/src-index.json 的人读文档 + 示例校验"
```

---

### Task 6: SKILL.md (router + onboarding)

**Files:**
- Create: `review-agent/SKILL.md`
- Create: `tests/test_skill_structure.py`

**Interfaces:**
- Consumes: All four phase reference docs by path (`references/phase-prep.md` etc.); easter-eggs.md; state-schema.md
- Produces: The user-facing entry point. Encodes routing rules so any consumer LLM can execute them without reading the spec.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_skill_structure.py
import re
from pathlib import Path


def test_skill_md_exists_and_under_100_lines(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    lines = text.splitlines()
    assert 1 <= len(lines) <= 100, f"SKILL.md should be 1-100 lines, got {len(lines)}"


def test_skill_md_has_frontmatter(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    assert text.startswith("---\n")
    fm_end = text.index("\n---\n", 4)
    fm = text[4:fm_end]
    assert "name:" in fm
    assert "description:" in fm


def test_skill_md_references_all_phase_docs(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    for ref in ["references/phase-prep.md",
                "references/phase-learn.md",
                "references/phase-summary.md",
                "references/phase-exam.md",
                "references/easter-eggs.md",
                "references/state-schema.md"]:
        assert ref in text, f"SKILL.md must reference {ref}"


def test_skill_md_contains_onboarding_text(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    # Onboarding fingerprints from spec section 3.3
    assert "我是你的复习助手" in text
    assert "src/" in text
    assert "少废话" in text


def test_skill_md_documents_subcommands(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    for cmd in ["prep", "learn", "summary", "exam"]:
        assert cmd in text, f"SKILL.md must document subcommand `{cmd}`"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_skill_structure.py -v`
Expected: FAIL — SKILL.md does not exist.

- [ ] **Step 3: Write `review-agent/SKILL.md`**

```markdown
---
name: review-agent
description: Use when the user wants to review or study a course chapter-by-chapter — preparing materials from a `src/` dump, generating chapter outlines, walking through study segments with notes and quizzes, and writing weighted summaries. Triggers on `/review-agent`, `prep`, `learn ch0N`, `summary ch0N`, `exam ch0N`, or natural language like "开始复习" / "学第 N 章" / "总结一下".
---

# review-agent — Router

You are the user's review assistant. This file is the entry point.
Detailed phase flows live in `references/` and are loaded on demand.

## Step 1: Read state

Read `<cwd>/.review-agent/state.json`. If it does not exist, this is a
first session — output the **Onboarding message** below, create the
`.review-agent/` directory, and write an initial `state.json` with
`current_phase: "onboarding"`. Then stop and wait for the user.

The state schema is documented in `references/state-schema.md`. Always
validate against `schemas/state.schema.json` before writing.

## Step 2: Parse intent (priority order)

1. **Explicit subcommand** — `prep`, `learn <chapter>`, `summary <chapter>`, `exam <chapter>`.
2. **Natural language keywords** — "准备" → prep, "学第N章" / "study ch N" → learn, "总结" → summary, "出题" / "试题" → exam.
3. **Inferred from state** — if neither matches, propose resuming the last
   recorded `current_phase` + `current_chapter`. Ask the user yes/no before
   proceeding.

## Step 3: Route to phase reference

Read the relevant reference and follow its flow:

- prep    → `references/phase-prep.md`
- learn   → `references/phase-learn.md`
- summary → `references/phase-summary.md`
- exam    → `references/phase-exam.md`

## Step 4: After every response

If the active phase is `learn` or `summary`, consult
`references/easter-eggs.md` for trigger evaluation. If a trigger fires
and `preferences.easter_eggs` is true, append the sampled egg to the end
of your response.

Then update `state.last_action` and `state.last_updated`, validate, and
write.

## Onboarding message (first session only)

> 我是你的复习助手。整个流程分四步：
>
> **① 准备**：你把资料丢进 `src/`（课件 PDF、讲稿、录像转录文字、往年题、大纲都行），我自动按章归类。
> **② 学习**：你说"学第 N 章"，我列计划、写笔记、出小题，引导你逐段学。
> **③ 总结**：一章结束我根据你卡过的地方写侧重总结。
> **④ 试题**：按知识点聚合往年题，按需生成模拟卷。
>
> **怎么和我交互：**
> - **命令式**：`/review-agent prep`、`learn ch02`、`summary ch02`、`exam ch02`
> - **自然语言**：直接说"开始准备""学第 2 章""我准备好了下一段"都行，我会推断。
> - **不说话也行**：直接编辑文件——`outline.md` 里删掉你已经懂的行（或加 `~~删除线~~` 跳过）、改 `chapter-state.json` 里的难点标记，下次我读到会自动调整侧重。
> - **随时打断**：学习过程中可以提问、要求展开某个概念、跳到别的段，我会记录到 `chapter-state.json` 的难点里供总结时用。
> - **彩蛋**：我偶尔会插入一些彩蛋，烦的话说"少废话"我就关掉，你也可以在 `.review-agent/easter-eggs.user.md` 里加自己的。
>
> 准备好了说"开始"，或者先把资料放进 `src/`。
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_skill_structure.py -v`
Expected: PASS — 5 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/SKILL.md tests/test_skill_structure.py
git commit -m "feat: SKILL.md 路由器 + onboarding + 结构测试"
```

---

### Task 7: phase-prep.md (preparation 4-step flow)

**Files:**
- Create: `review-agent/references/phase-prep.md`
- Create: `tests/test_phase_prep.py`

**Interfaces:**
- Consumes: `schemas/src-index.schema.json`, `assets/outline-template.md`
- Produces: A narrative that, when executed by an LLM, scans `src/`, classifies files, proposes a move plan, executes confirmed moves, and dispatches parallel subagents to produce `outline.md` per chapter.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_phase_prep.py
from pathlib import Path


REQUIRED_SECTIONS = [
    "Step 1",
    "Step 2",
    "Step 3",
    "Step 4",
]

REQUIRED_KEYWORDS = [
    "src-index.json",
    "src-snapshot",
    "manifest.md",
    "outline.md",
    "unclassified",
    "exams/raw",
    "subagent",  # parallel dispatch
    "manifest",
    "确认",  # explicit user confirmation gate
]


def test_phase_prep_has_all_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    for s in REQUIRED_SECTIONS:
        assert s in text, f"missing {s}"


def test_phase_prep_documents_classification_rules(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    # Spec section 4 Step 1: keyword rules
    for kw in ["slide", "课件", "真题", "syllabus", "讲稿", "transcript"]:
        assert kw in text, f"missing classification keyword {kw}"


def test_phase_prep_mentions_confirmation_gate(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    assert "确认" in text
    assert "快照" in text or "snapshot" in text.lower()


def test_phase_prep_dispatches_parallel_subagents(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    assert "并行" in text or "parallel" in text.lower()
    assert "subagent" in text.lower() or "子 agent" in text or "子agent" in text


def test_phase_prep_required_keywords(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    for kw in REQUIRED_KEYWORDS:
        assert kw in text, f"missing keyword {kw}"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_phase_prep.py -v`
Expected: FAIL — file does not exist.

- [ ] **Step 3: Write `review-agent/references/phase-prep.md`**

````markdown
# Phase: Preparation

Entered when the user says `prep`, "开始准备", or the state phase is `onboarding`
and the user has populated `src/`. Four checkpoint steps. The user can
interrupt at any step ("停"/"先这样").

## Step 1: Scan `src/` and build index

1. Recursively list files under `<course-root>/src/`. Skip `.review-agent/`
   and any existing `chapter-*/` directories.
2. For each file collect: relative path, extension, size, mtime, content
   hash (first 12 hex chars of SHA-256 over file bytes).
3. Classify type — rules first, LLM tie-break:
   - Filename matches `slide|课件|lecture|讲义|讲义` → **课件**
   - Filename matches `真题|试题|exam|期末|期中|past` → **往年题**
   - Filename matches `大纲|syllabus|outline|教学计划` → **大纲**
   - Filename matches `讲稿|transcript|字幕|录像` → **讲稿** (or **转录** if text)
   - Otherwise read first ~2000 chars (PDF → first 2 pages) and ask the
     LLM to pick one of {课件, 讲稿, 转录, 往年题, 大纲, 未知}.
4. Write `<course-root>/.review-agent/src-index.json` validating against
   `schemas/src-index.schema.json`. All files start `status: "pending"`.
5. Output to user: `扫描到 N 个文件：课件 X、讲稿 Y、往年题 Z、大纲 W、未知 V。`
   Ask if they want to continue. If they say stop, save and exit.

## Step 2: Decide chapter skeleton

In priority order:

1. **大纲 file exists** — Read it, extract the chapter list (number + title).
   Write to `state.json.chapters` with `source: "outline"`. Skip user
   confirmation; proceed to Step 3.
2. **No 大纲, but 课件 filenames carry chapter numbers** (e.g. `第3讲-反向传播.pdf`)
   — Cluster by parsed chapter number. Show the user the proposed list
   and require explicit confirmation.
3. **Neither** — LLM reads short summaries of each 课件 and proposes a
   chapter list. Show to user and require explicit confirmation.

Result: `state.json.chapters = [{id, title, source}]` where
`id` = `chapter-NN-<slug>`.

## Step 3: Generate move plan and execute on confirmation

1. For each entry in `src-index.json`, decide a target:
   - 课件 / 讲稿 / 转录 → `chapter-XX/raw/<slides|transcripts|misc>/<orig name>`,
     chapter inferred by filename + content
   - 往年题 → `exams/raw/<orig name>` (do NOT split by chapter)
   - 大纲 → `<course-root>/syllabus.md`
   - 未知 or LOW confidence → `src/unclassified/<orig name>` (still under src/)
2. Output the move plan as a Markdown table:

   ```
   | 源文件 | 目标位置 | 类型 | 把握 |
   |--------|----------|------|------|
   ```

   Ask the user to either confirm wholesale or call out specific rows to
   override (e.g. "录像那条放第 3 章").
3. **Do not move anything until the user replies confirming.**
4. Before executing: write `<course-root>/.review-agent/src-snapshot-<ISO ts>.json`
   recording the current `files[]` state (paths only) — this is the
   rollback record.
5. Execute moves:
   - Create target directories
   - Move (not copy) files
   - On filename collision, append `-2`, `-3`, etc.
   - Append a `moves[]` entry per file
   - Update each file's `status` to `"moved"` or `"unclassified"`
6. Write one `chapter-XX/raw/manifest.md` per chapter:
   - Source path
   - 1-2 sentence summary (LLM-generated from file head)
   - Content hash
7. Output a concise summary: `已移动 N 个文件到 M 章；K 个未分类放在 src/unclassified/。`

## Step 4: Generate outline.md per chapter (parallel subagents)

For each `chapter-XX/`, dispatch a subagent in parallel (one batch, one
message containing all dispatches). Each subagent's brief:

> Read every file under `chapter-XX/raw/`. Produce
> `chapter-XX/outline.md` following the format in
> `review-agent/assets/outline-template.md`. List concepts under three
> tiers: `[重点]`, `[重要]`, `[了解]`. Each line must include a
> one-sentence rationale and a source citation. Do not skip the source
> citation. Keep total length ≤ 200 lines.

After all subagents return, the main agent for each chapter:

1. Reads back `chapter-XX/outline.md`, hashes it, and writes
   `chapter-XX/chapter-state.json`:

   ```json
   {
     "phase": "prep-done",
     "outline_baseline": {"hash": "<first 12 hex chars of sha256>", "lines": ["..."]},
     "implicit_difficulties": [],
     "wrong_questions": [],
     "completed_segments": [],
     "easter_eggs_fired": [],
     "outline_edits": []
   }
   ```

2. Validates against `schemas/chapter-state.schema.json` before writing.

Finally, summarize for the user:

> 已生成 N 章 outline。建议先打开 outline.md 浏览，删掉你已经掌握的行
> （或加 `~~删除线~~` 跳过），然后说"学第 N 章"开始。

Set `state.current_phase = "idle"` and `state.last_action = "prep-complete"`.
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_phase_prep.py -v`
Expected: PASS — 5 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/phase-prep.md tests/test_phase_prep.py
git commit -m "feat: 准备阶段四步流程文档 + 结构测试"
```

---

### Task 8: phase-learn.md (learning 5-step flow)

**Files:**
- Create: `review-agent/references/phase-learn.md`
- Create: `tests/test_phase_learn.py`

**Interfaces:**
- Consumes: `chapter-XX/outline.md`, `chapter-XX/chapter-state.json`, `references/easter-eggs.md`
- Produces: A narrative encoding章开场→段笔记→对话追踪→段末小测→彩蛋钩子.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_phase_learn.py
from pathlib import Path


def test_phase_learn_has_five_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    for s in ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]:
        assert s in text


def test_phase_learn_requires_motivation_sections(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # 章 plan.md must contain "本章在讲什么" + "为什么要学这章"
    assert "本章在讲什么" in text
    assert "为什么要学这章" in text
    # Per-segment notes must contain "这一段在讲什么" + "为什么引入这些概念"
    assert "这一段在讲什么" in text
    assert "为什么引入这些概念" in text


def test_phase_learn_notes_template_lists_required_lines(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # Per concept: "为什么需要它" + "直觉" required
    assert "为什么需要它" in text
    assert "直觉" in text


def test_phase_learn_documents_term_routing(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # If concept appeared before → link, do not restate
    assert "之前" in text and ("不重述" in text or "不重复" in text)
    # Cross-chapter big concepts go into concepts/
    assert "concepts/" in text


def test_phase_learn_implicit_difficulty_signals(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "implicit_difficulties" in text
    # At least three signal examples
    for sig in ["追问", "没懂", "答错"]:
        assert sig in text


def test_phase_learn_quiz_constraints(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "quizzes/" in text
    assert "<details>" in text  # answer folding
    assert "wrong_questions" in text


def test_phase_learn_easter_egg_hook_at_end(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "easter-eggs.md" in text
    assert "末尾" in text


def test_phase_learn_400_line_constraint(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "400" in text  # the cap is mentioned
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_phase_learn.py -v`
Expected: FAIL — file does not exist.

- [ ] **Step 3: Write `review-agent/references/phase-learn.md`**

````markdown
# Phase: Learning

Entered when the user says `learn <ch>` or "学第 N 章". Three nested
loops: chapter → segment → conversation.

## Step 1: Chapter kickoff (once per chapter)

1. Read `chapter-XX/outline.md` and `chapter-XX/chapter-state.json`.
2. Filter out lines the user has deleted or marked `~~...~~`. Compare
   current outline to `outline_baseline.lines` to also record edits to
   `outline_edits[]` (`op: "deleted"` / `"struck"` / `"added"`).
3. Cluster the remaining points into 3-6 **学习段** (segments). Aim for
   one topical group per segment. Estimate time per segment using:
   - 重点 → 10-15 min each
   - 重要 → 5-8 min
   - 了解 → 2-3 min
   - Cap segment total ≤ 45 min
4. Write `chapter-XX/plan.md`. **Required top-of-file sections** (in order):

   ```markdown
   # 第 N 章 学习计划（预估 XhYYmin）

   ## 本章在讲什么
   <一段大白话，≤ 80 字，整章解决的核心问题>

   ## 为什么要学这章
   <一段大白话，≤ 80 字：在课程里的位置、解决前面什么遗留、为后面铺垫什么>

   ## 段 1：<标题>（X 分钟）
   - [重点] 决策超平面
   - ...

   ## 段 2：<标题>（X 分钟）
   - ...
   ```

5. Show the user the plan summary + ask "从段 1 开始吗？". Wait for OK.
6. Update `state.current_chapter`, `state.current_phase = "learn"`,
   `state.current_segment = 1`.

## Step 2: Per-segment notes

On entering segment N:

1. First, output to the user a brief **段开场**: 1-2 sentences for
   "这一段在讲什么" and 1-2 sentences for "为什么引入这些概念" (the
   motivation — what problem these concepts solve, how they connect to
   prior concepts). Do **not** just list terms.
2. Create `chapter-XX/notes/0N-<段标题>.md`. **Fixed structure:**

   ```markdown
   # 段 N：<标题>

   ## 这一段在讲什么
   <1-2 句>

   ## 为什么引入这些概念
   <1-2 句动机：解决什么问题、和前面什么概念衔接>

   > 学完这段你应该能回答：
   > - <问题 1>
   > - <问题 2>

   ## 核心要点
   - **<术语>**
     - 为什么需要它：<1 句引入动机>
     - 定义：<一句话>
     - 直觉：<比喻或图景>
     - 与之前的关系：<引用 [link]>
     - 来源：raw/slides/xxx §3

   ## 易错点
   - ...

   ## 与本章其他概念的联系
   - ...
   ```

3. **Term routing strategy** while writing the notes:
   - **Appeared in a previous chapter / segment** → add one line referencing
     the existing file (`> 之前在 [chapter-01-foo/notes/02-bar.md](...)
     介绍过，简而言之：xxx`) and **do not** restate.
   - **New, cross-segment big concept** (e.g. 梯度, 链式法则) → create
     or append `chapter-XX/concepts/<concept>.md`. In the segment note
     reference it with `[详见 concepts/梯度.md](...)`.
   - **Small detail** → expand inline in 2-3 lines.

4. **Hard constraints**:
   - Single notes file ≤ 400 lines.
   - Avoid prose blocks of ≥ 4 consecutive lines. Prefer bullets,
     pseudocode fences, and tables.
   - Every core 要点 must include both `为什么需要它` and `直觉` lines.
   - 大白话 always; do not stack new jargon on jargon.

5. After writing, tell the user the file path and the "学完这段你应该
   能回答" list. Prompt: "看完笔记可以问我任何问题，准备好说『下一步』
   我出几道题".

## Step 3: In-segment conversation and implicit difficulty tracking

The user asks questions, you answer. Two non-obvious obligations:

1. **Reference, do not restate** for old concepts. If the user asks
   something covered in a previous segment, respond with a brief
   pointer (`这个和 ch01 的 [激活函数](../../chapter-01/notes/02.md) 是
   同一个东西`), not a recap.

2. **Implicit difficulty tracking** — after each round, decide whether
   to append to `chapter-state.json.implicit_difficulties`:

   Signals that warrant a record:
   - The user追问 the same concept ≥ 2 times in this segment
   - The user explicitly says "我没懂" / "再讲一遍"
   - The user 答错 a related quiz question
   - The user uses a term incorrectly
   - The user gets stuck on the same proof / derivation step twice

   Record format:

   ```json
   {"concept": "<name>", "signal": "<short reason>", "segment": N, "ts": "<iso>"}
   ```

3. If the user says "这点我懂了", ask if they want to delete that line
   from `outline.md`. If yes, edit `outline.md` and append a matching
   `outline_edits[]` entry.

4. When the user says "下一步" / "出题" / "段末小测", go to Step 4.

## Step 4: End-of-segment quiz

1. Write `chapter-XX/quizzes/0N-<段>.md` with 3-5 questions:
   - Type mix: 1 填空, 1 概念辨析, 1 计算/推导, 1 应用. Sub the application
     question if the material is purely conceptual.
   - Coverage: this segment's `[重点]` lines AND every concept currently
     in `chapter-state.json.implicit_difficulties` for this segment.
   - File format: stems first, then a `<details><summary>参考答案</summary>...</details>`
     fold per question — so users can attempt before checking.

2. User dictates answers; you grade. For each incorrect answer, append
   to `chapter-state.json.wrong_questions`:

   ```json
   {"segment": N, "q_ref": "quizzes/0N-段.md#Q2", "user_answer": "...", "correct": false}
   ```

3. Mark `completed_segments[]` with N. Ask whether to continue to
   segment N+1 or pause. If all segments are done, suggest moving to
   the summary phase.

## Step 5: Easter egg hook

After Steps 2, 3, and 4 produce their main response content, but
**before** sending it, evaluate `references/easter-eggs.md` rules:

- If `state.preferences.easter_eggs` is false, skip.
- If session egg count ≥ 2, skip.
- Roll ~30%; on hit, sample one entry per the pool rules and append at
  the very 末尾 of the response (after an empty line, no decoration).
- Record the chosen text into `chapter-state.json.easter_eggs_fired[]`.
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_phase_learn.py -v`
Expected: PASS — 8 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/phase-learn.md tests/test_phase_learn.py
git commit -m "feat: 学习阶段五步流程文档 + 结构测试"
```

---

### Task 9: phase-summary.md (summary 4-step flow)

**Files:**
- Create: `review-agent/references/phase-summary.md`
- Create: `tests/test_phase_summary.py`

**Interfaces:**
- Consumes: `chapter-XX/outline.md` (current), `chapter-state.json.outline_baseline`, `implicit_difficulties`, `wrong_questions`
- Produces: Generates `chapter-XX/summary.md` with weighted emphasis

- [ ] **Step 1: Write the failing test**

```python
# tests/test_phase_summary.py
from pathlib import Path


def test_phase_summary_has_four_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    for s in ["Step 1", "Step 2", "Step 3", "Step 4"]:
        assert s in text


def test_phase_summary_uses_three_evidence_sources(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "outline_baseline" in text
    assert "implicit_difficulties" in text
    assert "wrong_questions" in text


def test_phase_summary_weight_buckets(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    for w in ["高权重", "中权重", "跳过"]:
        assert w in text


def test_phase_summary_high_weight_must_cite_user_difficulty(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "踩过的坑" in text


def test_phase_summary_exam_handoff_present(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "试题" in text
    assert "phase-exam" in text or "进入试题阶段" in text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_phase_summary.py -v`
Expected: FAIL.

- [ ] **Step 3: Write `review-agent/references/phase-summary.md`**

````markdown
# Phase: Summary

Entered when the user says `summary <ch>` or "总结第 N 章", or when
`chapter-state.json.completed_segments` covers every planned segment.

## Step 1: Read three evidence sources

1. Current `chapter-XX/outline.md` vs `chapter-state.json.outline_baseline.lines`:
   - 被用户删除的行 → user-mastered (do not cover in summary)
   - 被加 `~~...~~` 的行 → user-skip (do not cover)
   - 保留的行 → must cover
   - 用户新增的行（不在 baseline）→ user-flagged 高权重
2. `chapter-state.json.implicit_difficulties` — agent-observed pain points
3. `chapter-state.json.wrong_questions` — objective weak spots

## Step 2: Merge into a weighted plan

Build an internal table:

| concept | sources | weight |
|---------|---------|--------|

Weight assignment:
- 高权重 — appears in (kept outline) AND (implicit_difficulties OR wrong_questions),
  OR user-added the line
- 中权重 — appears in kept outline only
- 跳过 — user-deleted or struck; do not include

## Step 3: Write `chapter-XX/summary.md`

Structure (sections in order):

```markdown
# 第 N 章 复习总结

## 一句话本章讲什么
<≤ 30 字>

## 必须吃透的（高权重）
### <概念>
- 直觉：<3 行>
- 核心公式 / 步骤：<伪代码>
- 你踩过的坑：<引用 chapter-state.json 中的具体 implicit_difficulties or wrong_questions entry>
- 巩固题：<1 题，链接到 quizzes/0N.md#Qk>
- 详见：[notes/0N-段.md#锚点](...)

### <下一个高权重概念>
...

## 仍需巩固的（中权重）
- **<概念>**：<2 行说明>，详见 [...](...)

## 一图流（可选）
<ASCII 或 mermaid，把高权重概念串起来。可省略。>

## 与下一章的衔接
<下一章会用到本章哪些概念，1-2 句>

## 下一步：试题
我可以为你：
1. 按本章知识点聚合往年题 → `exams/by-topic/`
2. 生成一份切中你薄弱点的模拟卷 → `exams/mock-<日期>.md`

说"出试题"开始。（功能开发中。）
```

**Constraints:**
- 不复述用户已删除的行。
- 每个高权重条目必须引用一个具体的"踩过的坑"（implicit_difficulties 或 wrong_questions 中的一条），用引号或斜体标出。
- 中权重一句话带过 + 链接；跳过权重不出现。
- 一图流是可选的，没有自然的串联结构就省略。

## Step 4: Hand back to user

Output:

> 总结写完了，路径在 `chapter-XX/summary.md`。你可以：
> - 直接读
> - 觉得哪条不该高权重 → 改 summary.md，下次我读到会调整
> - 说"再深入讲讲 X" → 我在本对话展开
> - 说"进入试题阶段" → 跑 `references/phase-exam.md`

Then:

1. Set `chapter-state.json.phase = "summary-done"`.
2. Set `state.chapters[N].completion = 1.0`,
   `state.chapters[N].phase = "summary-done"`.
3. Set `state.current_phase = "idle"`,
   `state.last_action = "summary-complete:<chapter>"`.
4. Evaluate easter-egg hook (same rules as phase-learn).
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_phase_summary.py -v`
Expected: PASS — 5 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/phase-summary.md tests/test_phase_summary.py
git commit -m "feat: 总结阶段四步流程文档 + 结构测试"
```

---

### Task 10: phase-exam.md (MVP stub)

**Files:**
- Create: `review-agent/references/phase-exam.md`
- Create: `tests/test_phase_exam.py`

**Interfaces:**
- Consumes: state
- Produces: A placeholder that outputs a "coming soon" message and records why nothing happened

- [ ] **Step 1: Write the failing test**

```python
# tests/test_phase_exam.py
from pathlib import Path


def test_phase_exam_is_stub_with_placeholder_message(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    assert "试题阶段正在开发中" in text
    assert "exams/raw" in text


def test_phase_exam_documents_full_future_design(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Future design must be retained as a reference, even if not executed
    assert "by-topic" in text
    assert "mock-" in text
    assert "模拟卷" in text


def test_phase_exam_explicitly_blocks_execution(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Must call out: do not actually generate anything in MVP
    assert "MVP" in text or "当前版本不执行" in text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_phase_exam.py -v`
Expected: FAIL.

- [ ] **Step 3: Write `review-agent/references/phase-exam.md`**

````markdown
# Phase: Exam (MVP stub)

**MVP behavior:** Do NOT generate any aggregated past papers or mock
exams. Output the placeholder message below and exit.

## What to output

> 试题阶段正在开发中。当前可手动浏览 `exams/raw/` 下的原题。
> 下个版本会支持：
> 1. 按本章知识点聚合往年题 → `exams/by-topic/<知识点>.md`
> 2. 生成切中你薄弱点的模拟卷 → `exams/mock-<日期>.md`

After printing, set `state.last_action = "exam-stub-shown"` and return
to idle.

## Future design (retained for future implementation, do NOT execute in MVP)

### Step 1: aggregate past papers by topic

- Scan `exams/raw/` recursively
- Dispatch parallel subagents — one per paper — to tag each question
  with one or more knowledge concepts and emit normalized JSON:
  `{exam, q_num, type, concepts, stem, answer}`
- Merge by concept and write `exams/by-topic/<concept>.md`
- Build an `exams/index.md` listing every concept and its question count

### Step 2: mock exam generation

- Read `chapter-state.json` for the target chapter(s); rank weak
  concepts by combined `implicit_difficulties` + `wrong_questions` weight
- Use `exams/by-topic/<concept>.md` as the style/difficulty reference
- LLM authors new questions (do NOT copy past papers — verify by hash);
  match the question-type and difficulty distribution of the closest
  real exam
- Write `exams/mock-<date>.md` with per-question annotations:
  考点、参照题、预计难度、预计时长

### Step 3: grading and follow-up

- Accept the user's answers verbally
- Grade; append misses to `chapter-state.json.wrong_questions`
- Suggest returning to the relevant segment notes or summary
````

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_phase_exam.py -v`
Expected: PASS — 3 tests passing.

- [ ] **Step 5: Commit**

```bash
git add review-agent/references/phase-exam.md tests/test_phase_exam.py
git commit -m "feat: 试题阶段 MVP 占位 + 完整未来设计存档"
```

---

### Task 11: Sample course fixture + acceptance scenarios

**Files:**
- Create: `tests/fixtures/sample-course/src/syllabus.md`
- Create: `tests/fixtures/sample-course/src/第1讲-信号.md`
- Create: `tests/fixtures/sample-course/src/第2讲-Z变换.md`
- Create: `tests/fixtures/sample-course/src/2023期末.md`
- Create: `tests/test_acceptance.py`

**Interfaces:**
- Consumes: full skill package
- Produces: A minimal sample course usable for manual E2E walk-throughs. The acceptance test does NOT invoke an LLM — it validates that fixtures are well-formed and that the skill package cross-references all resolve.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_acceptance.py
import re
from pathlib import Path

import pytest


def test_fixture_sample_course_has_minimum_materials(repo_root: Path):
    src = repo_root / "tests" / "fixtures" / "sample-course" / "src"
    assert (src / "syllabus.md").exists()
    assert (src / "第1讲-信号.md").exists()
    assert (src / "第2讲-Z变换.md").exists()
    assert (src / "2023期末.md").exists()


def test_fixture_syllabus_lists_two_chapters(repo_root: Path):
    text = (repo_root / "tests" / "fixtures" / "sample-course" / "src" / "syllabus.md").read_text()
    assert "第 1 章" in text or "第1章" in text
    assert "第 2 章" in text or "第2章" in text


def test_skill_internal_links_resolve(skill_root: Path):
    """Every relative path mentioned inside SKILL.md and references/*.md
    that points into the skill package must exist."""
    candidates = [skill_root / "SKILL.md"] + list((skill_root / "references").glob("*.md"))
    pattern = re.compile(r"(references/[\w\-.]+\.md|schemas/[\w\-.]+\.json|assets/[\w\-.]+\.md)")
    missing = []
    for f in candidates:
        text = f.read_text()
        for ref in pattern.findall(text):
            target = skill_root / ref
            if not target.exists():
                missing.append((f.name, ref))
    assert not missing, f"broken internal references: {missing}"


def test_phase_docs_all_load(skill_root: Path):
    for name in ["phase-prep.md", "phase-learn.md", "phase-summary.md", "phase-exam.md",
                 "easter-eggs.md", "state-schema.md"]:
        path = skill_root / "references" / name
        assert path.exists()
        assert path.stat().st_size > 200, f"{name} looks too small to be real content"


def test_skill_md_under_line_cap(skill_root: Path):
    assert len((skill_root / "SKILL.md").read_text().splitlines()) <= 100
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_acceptance.py -v`
Expected: FAIL on fixture-existence tests.

- [ ] **Step 3: Write `tests/fixtures/sample-course/src/syllabus.md`**

```markdown
# 数字信号处理 · 教学大纲

## 第 1 章 信号与系统
- 1.1 离散时间信号
- 1.2 线性时不变系统
- 1.3 卷积

## 第 2 章 Z 变换
- 2.1 Z 变换定义
- 2.2 收敛域
- 2.3 性质与反变换
```

- [ ] **Step 4: Write `tests/fixtures/sample-course/src/第1讲-信号.md`**

```markdown
# 第 1 讲：离散时间信号与 LTI 系统

## 核心概念
- 离散时间信号 x[n]：定义在整数 n 上的序列
- 单位脉冲 δ[n]：n=0 时为 1，其余为 0
- 线性时不变 (LTI) 系统：满足线性和时不变两条性质
- 卷积：y[n] = x[n] * h[n] = Σ x[k] h[n-k]

## 为什么引入卷积
LTI 系统的输入输出关系可由单位脉冲响应 h[n] 完全决定。卷积是把
"对每个时刻输入单独求响应再叠加"这件事压缩成一个求和。
```

- [ ] **Step 5: Write `tests/fixtures/sample-course/src/第2讲-Z变换.md`**

```markdown
# 第 2 讲：Z 变换

## Z 变换定义
对序列 x[n]，X(z) = Σ x[n] z^{-n}。

## 收敛域 (ROC)
使级数收敛的 z 集合。形状由序列衰减性决定。

## 为什么引入 Z 变换
卷积在时域是求和，在 Z 域变成乘积。线性差分方程的求解从迭代变成
代数操作。
```

- [ ] **Step 6: Write `tests/fixtures/sample-course/src/2023期末.md`**

```markdown
# 2023 期末

## 一、填空（每空 4 分）
1. LTI 系统由 ___ 完全决定。
2. 卷积的交换律：x[n] * h[n] = ___。

## 二、计算（每题 10 分）
1. 求序列 x[n] = (1/2)^n u[n] 的 Z 变换，并指出 ROC。
2. 已知 X(z) = z / (z - 0.5)，|z| > 0.5，求 x[n]。
```

- [ ] **Step 7: Run tests to verify they pass**

Run: `pytest tests/test_acceptance.py -v`
Expected: PASS — 5 tests passing.

- [ ] **Step 8: Commit**

```bash
git add tests/fixtures tests/test_acceptance.py
git commit -m "test: 样本课程 fixture + 链接完整性 / 文件大小验收测试"
```

---

### Task 12: Final integration — full test suite + README polish

**Files:**
- Modify: `README.md`
- Create: `MANUAL-E2E.md` (in repo root)

**Interfaces:**
- Consumes: All previous tasks
- Produces: A documented manual end-to-end walkthrough that an installer can follow to validate the skill against the fixture, plus a confirmed-green full pytest run.

- [ ] **Step 1: Run the full test suite**

Run: `pytest -v`
Expected: All tests pass. Count must equal the sum from Tasks 2-11.
If anything fails, fix in the task that owns the file before continuing.

- [ ] **Step 2: Write `MANUAL-E2E.md`**

```markdown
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
```

- [ ] **Step 3: Update `README.md` with project structure + test commands**

```markdown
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
```

- [ ] **Step 4: Run the full test suite one more time**

Run: `pytest -v`
Expected: All tests pass, no warnings about unused fixtures.

- [ ] **Step 5: Commit**

```bash
git add README.md MANUAL-E2E.md
git commit -m "docs: 端到端手动验证文档 + README 完善"
```

- [ ] **Step 6: Tag MVP**

```bash
git tag mvp-v0.1.0
git log --oneline
```

Expected output: 12 commits ending at `mvp-v0.1.0`.

---

## Self-Review

**Spec coverage check** (skim each section of `docs/superpowers/specs/2026-06-21-review-agent-design.md`):

| Spec section | Implemented in |
|--------------|----------------|
| 1 目标与范围 (MVP scope: 1/2/4 + 3/5 stub) | Tasks 7 (prep), 8 (learn), 9 (summary), 10 (exam stub), 4 (easter) |
| 2.1 Skill 包结构 | Tasks 1, 6 |
| 2.2 用户工作区 | Task 7 (created by phase-prep at runtime) |
| 2.3 关键约定 (outline 三档、state.json) | Tasks 2, 3, 5 |
| 3 主 skill 路由 | Task 6 |
| 3.3 Onboarding 文案 | Task 6 (verbatim) |
| 3.4 偏好开关 | Task 4 (easter), Task 6 (state mutation rules) |
| 4 准备阶段四步 | Task 7 |
| 5 学习阶段五步 | Task 8 |
| 5 强制约束 (400 行, 为什么需要它 / 直觉) | Task 8 |
| 6 总结阶段四步 | Task 9 |
| 7 彩蛋系统 | Task 4 |
| 8 试题阶段 | Task 10 (stub + retained design) |
| 9 双端兼容 | Task 6 (tool-neutral language in SKILL.md) |
| 10 MVP 验收 | Task 11 (acceptance) + Task 12 (manual E2E) |

No gaps.

**Placeholder scan:** searched for TBD / TODO / "fill in" / "similar to" — none present.

**Type consistency:**
- Schema property names (`outline_baseline`, `implicit_difficulties`, `wrong_questions`, `easter_eggs_fired`, `outline_edits`, `exam_dates`) are spelled identically across Tasks 2 (schemas), 5 (doc), 6 (SKILL routing), 7-9 (phase flows). Verified by string search above.
- Phase enums (`prep` / `learn` / `summary` / `exam` / `idle` / `onboarding`) match across SKILL.md, state.schema.json, and chapter-state.schema.json.

---

## Execution Handoff

**Plan complete and saved to `docs/superpowers/plans/2026-06-21-review-agent-mvp.md`. Two execution options:**

**1. Subagent-Driven (recommended)** — I dispatch a fresh subagent per task, review between tasks, fast iteration.

**2. Inline Execution** — Execute tasks in this session using executing-plans, batch execution with checkpoints.

**Which approach?**
