# review-agent

> [中文](./README.md) · English (you are here)

A Claude Code / Codex compatible skill package that walks you through chapter-by-chapter exam preparation: organize materials, guide study, write personalized summaries, generate and grade mock exams. **Built for Chinese university students preparing for exams** (but works for any structured chapter-based review).

Design doc: `docs/superpowers/specs/2026-06-21-review-agent-design.md`
Implementation plan: `docs/superpowers/plans/2026-06-21-review-agent-mvp.md`

---

## Install

**Two steps.** Pick either approach (replace `/Users/hguan/Desktop/复习agent` with wherever you cloned this repo).

### Option A: Symlink (recommended — source edits take effect immediately)

```bash
ln -s /Users/hguan/Desktop/复习agent/review-agent ~/.claude/skills/review-agent
```

For Codex:

```bash
ln -s /Users/hguan/Desktop/复习agent/review-agent ~/.codex/skills/review-agent
```

### Option B: Copy (snapshot — won't track repo changes)

```bash
cp -R /Users/hguan/Desktop/复习agent/review-agent ~/.claude/skills/review-agent
```

### Use it

Go into any course directory (drop your materials into `src/`), launch Claude Code, then:

```
/review-agent           ← explicit trigger
开始复习                 ← natural language works too
学第 2 章                ← say your intent directly
```

First run shows an onboarding message, then creates `.review-agent/state.json` to track progress.

---

## Cheatsheet

| Want to | Say |
|---------|-----|
| Organize materials from `src/` | `/review-agent prep` or "开始准备" |
| Study chapter N | `learn ch02` or "学第 2 章" |
| Generate a summary for the current chapter | `summary ch02` or "总结一下" |
| Aggregate past exams by topic | `exam ch02` or "聚合往年题" |
| Generate a mock paper targeting your weak spots | "出模拟卷" |
| Grade your attempt at a mock paper | "批改" or "我写完了" |
| Skip content you already know | Edit `outline.md`, delete that line (or add `~~strikethrough~~`) |
| Flag a difficulty | Just say "I didn't get this" / "explain convolution again"; the agent records it automatically |
| Turn off easter eggs | Say "少废话" |
| Change the exam date | Edit `exam_dates` in `.review-agent/state.json` |

---

## What This Tool Does

Drop it into Claude Code, run it in a course directory, and it will:

### 📂 Organize your materials automatically
- Scans whatever you dump into `src/` — **lecture slide PDFs, professor notes, recording transcripts, past exams, syllabus** — and figures out which chapter each file belongs to
- Shows you a **move plan and asks for explicit confirmation** (never moves a file until you say yes); snapshots the original state to `src-snapshot-<timestamp>.json` for rollback
- Files end up under `chapter-01-*/raw/`, `chapter-02-*/raw/`, `exams/raw/`; anything it can't classify stays in `src/unclassified/`

### 🗂️ Generate per-chapter outlines
- Writes `outline.md` for each chapter, tiered into `[重点]` (critical) / `[重要]` (important) / `[了解]` (familiarity)
- Every entry cites its **source** (which slide deck, which page) so you can always trace back
- **The outline is for you to read AND to edit** — lines you delete or strike through are mastery signals the agent honors during summary

### 📖 Guide chapter learning
- Splits each chapter into **3-6 study segments**, ≤45 minutes each, with time budgets
- Before each chapter and each segment, opens with:
  - **What this is** — what the concept/chapter is about
  - **Why it was introduced** — what problem it solves
  - Builds motivation before piling on formulas
- After each segment, writes **notes** `notes/0N-*.md` (single file ≤400 lines); every core term gets two required lines:
  - **Why we need it** — motivation, not definition
  - **Intuition** — a plain-language gloss that bypasses the formal definition
- Concepts that appear across chapters are **never restated, only linked**; standalone big concepts get their own `concepts/<name>.md`

### ❓ Per-segment quizzes
- Each segment ends with **3-5 questions** (mix of multiple choice / true-false / short answer / derivation)
- Answers hidden inside `<details>` folds — do them first, peek after
- Wrong answers go into `chapter-state.json.wrong_questions[]` and get revisited in the summary

### 🔍 Quietly track where you got stuck
- Repeat questions, requests to re-explain, jumping ahead and coming back — these are written into `implicit_difficulties[]`
- **You don't have to declare "I didn't get this"** — the agent observes the conversation and infers
- Summaries weight these spots more heavily

### ✍️ Write a summary built for you specifically
- Diffs your **current** `outline.md` against the `outline_baseline` snapshot from prep:
  - Lines you deleted → you said you've mastered them → **omitted from the summary entirely**
  - `~~struck~~` lines → skipped
  - Surviving lines + implicit difficulties + wrong-question log → **weighted into focus areas**
- The summary has three tiers: **Must master (high weight)** / **Still need consolidation (medium)** / **Quick review (low)**
- Each high-weight entry follows this structure: **what / why introduced → intuition → core formula → pitfalls you hit (cites specific difficulty records) → consolidation question → see also**
- Never restates content you already deleted (it trusts your judgment)

### 📝 Exam phase
- **Aggregate past papers**: scans `exams/raw/`, fans out parallel subagents that tag each question with concepts, reverse-indexes them into `exams/by-topic/<concept>.md` with `exams/index.md` as the entry
- **Mock paper generation**: ranks weak concepts via `implicit_difficulties + wrong_questions + [重点]` weighting, mirrors the question-type/difficulty distribution of real papers, and **the LLM authors brand-new questions** (sha1 hashes block any verbatim reuse) into `exams/mock-<chapter>-<date>.md`
- **Grading**: scores against the reference answer (objective questions strict, subjective by points), appends every miss back to `chapter-state.json.wrong_questions[]`, and points you at the segment notes or by-topic file for the concept you missed most
- Index schema: `review-agent/schemas/exams-index.schema.json`

### 🥚 "Exam panic week" easter eggs
- **Won't bother you during normal study.** Only triggers when an exam date is ≤7 days out (the "exam panic week")
- 30% probability per response, max 2 per session, rendered only at the **end** of the response (doesn't interrupt content)
- Content is curated from viral Chinese student-meltdown memes (short one-liners + one long viral video transcript), going for the "awkwardly generic pep-talk" vibe
- Annoyed? Say **"少废话"** ("cut the chatter") and it shuts off permanently
- You can add your own curated memes to `.review-agent/easter-eggs.user.md`

### 💾 Full state persistence
- Progress, preferences, difficulty records, wrong answers, easter-egg history all land on disk in `.review-agent/`
- Close the session, come back tomorrow — the agent reads state and resumes where you stopped
- All JSON files are schema-validated; writes use `tmp + rename` for atomicity, so a crash won't corrupt state

### 🔄 Three interaction modes — pick any
| Mode | Examples |
|------|----------|
| **Slash commands** | `/review-agent prep`, `learn ch02`, `summary ch02` |
| **Natural language** | "Let's start reviewing", "study chapter 2", "I'm ready for the next segment", "give me a summary" |
| **Just edit files** | Delete lines from `outline.md` / modify difficulty entries in `chapter-state.json` |

---

## Core Logic

The whole skill is a **state machine + router**. The LLM doesn't rely on memory — all progress lives on disk under `.review-agent/`, read before every response and written after.

### Five-phase pipeline

```
 src/ materials       Prep           Learn            Summary           Exam
   ┌─┐               ┌──┐ outline   ┌──┐ notes      ┌──┐ summary      ┌──┐
   │ │  ─ classify ►│  │ 3 tiers   │  │ quizzes    │  │ weighted     │  │ by-topic aggregate
   │ │  ─ archive  ►│  │ ──────►   │  │ + records  │  │ ──────►      │  │ mock paper + grading
   └─┘               └──┘           └──┘            └──┘              └──┘
```

### Two tracks of user signal

Files are the interface — you don't have to keep talking to the agent; editing files is also a valid signal:

| Signal type | Where it shows up | What the agent does |
|-------------|------|---------------------|
| **Explicit edits** (high-bandwidth) | Delete lines from `outline.md` / `~~strike~~` | **Skip entirely** in the summary |
| **Implicit signals** (low-bandwidth) | Repeat questions, getting stuck, wrong quiz answers | Written to `chapter-state.json.implicit_difficulties[]` / `wrong_questions[]`, **amplified** in summary weighting |

### State files

```
<course-directory>/
└── .review-agent/
    ├── state.json              # global: current phase, chapter, preferences, exam_dates
    └── chapter-XX/
        └── chapter-state.json  # per-chapter: outline_baseline, implicit_difficulties, wrong_questions, easter_eggs_fired
```

All JSON files have schemas (`review-agent/schemas/`) and are validated before every write. Atomic writes via `tmp + rename` prevent crash corruption. See `references/state-schema.md`.

### Router = lazy loading

`SKILL.md` is 64 lines. It does exactly 4 things: read state → parse intent (subcommand / natural language / state inference) → route to the right `references/phase-*.md` → write state back. Each phase doc is maintained independently and loaded on demand, so the LLM doesn't need to swallow the whole flow into context.

```
review-agent/
├── SKILL.md                    # router + onboarding
├── references/
│   ├── phase-prep.md           # preparation phase flow
│   ├── phase-learn.md          # learning phase flow
│   ├── phase-summary.md        # summary phase flow
│   ├── phase-exam.md           # exam phase (aggregate / mock / grade)
│   ├── easter-eggs.md          # trigger rules + content pool
│   └── state-schema.md         # human-readable state docs
├── schemas/                    # JSON schemas
│   ├── state.schema.json
│   ├── chapter-state.schema.json
│   ├── src-index.schema.json
│   └── exams-index.schema.json
└── assets/
    └── outline-template.md     # 3-tier outline template
```

---

End-to-end manual verification checklist in `MANUAL-E2E.md`. For modifying the skill source or running tests, see `pyproject.toml`.
