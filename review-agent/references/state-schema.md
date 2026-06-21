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

- Always read the existing file first, mutate in-memory, then write back atomically. Write to `<file>.tmp` first, then rename over the original. Never partial-write the destination.
- `state.last_updated` must be set to current UTC ISO-8601 on every write.
- For new chapters, append to `state.chapters` and initialize a fresh
  `chapter-state.json` with empty arrays.
- Never delete an entry from `src-index.json` — use `status: "unclassified"`
  or add a reverse entry to `moves[]`.
