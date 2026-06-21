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
   and require explicit confirmation (用户必须明确回复『确认』).
3. **Neither** — LLM reads short summaries of each 课件 and proposes a
   chapter list. Show to user and require explicit confirmation (用户必须明确回复『确认』).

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
