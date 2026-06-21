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
- 是什么 / 为什么引入：<1-2 行，先说清这个概念是什么、为什么要引入它，再展开>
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
