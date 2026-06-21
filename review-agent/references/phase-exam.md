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
