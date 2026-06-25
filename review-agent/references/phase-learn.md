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
     - 怎么用：<拿到题目后具体的操作步骤，编号 1./2./3.，写"手指头怎么动">
     - 与之前的关系：<引用 [link]>
     - 来源：raw/slides/xxx §3

   ## 手把手算一遍
   <对本段每个可计算/可推导/有固定流程的概念，至少给一个带真实数字的完整算例。
   要求：把每一步都写出来（不能跳步），让用户能照着复现。优先用 pseudocode/编号步骤/逐行表格。>
   - 例：势能法 · 栈，初始空栈，依次 PUSH a、PUSH b、MULTIPOP(2)
     1. Φ=栈中元素数，初始 Φ₀=0
     2. PUSH a：c=1，Φ:0→1，ĉ=1+(1−0)=2
     3. PUSH b：c=1，Φ:1→2，ĉ=1+(2−1)=2
     4. MULTIPOP(2)：c=2，Φ:2→0，ĉ=2+(0−2)=0
     5. 合计 ĉ=4 ≥ 真实 c=4 ✓

   ## 易错点
   - ...

   ## 与本章其他概念的联系
   - ...
   ```

3. **Term routing strategy** while writing the notes:
   - **Appeared in a previous chapter / segment** → add one line referencing
     the existing file (`> 之前在 [chapter-01-foo/notes/02-bar.md](...)
     介绍过，简而言之：xxx`) and **do not** restate（不重述，只链接）.
   - **New, cross-segment big concept** (e.g. 梯度, 链式法则) → create
     or append `chapter-XX/concepts/<concept>.md`. In the segment note
     reference it with `[详见 concepts/梯度.md](...)`.
   - **Small detail** → expand inline in 2-3 lines.

4. **Hard constraints**:
   - Single notes file ≤ 400 lines.
   - Avoid prose blocks of ≥ 4 consecutive lines. Prefer bullets,
     pseudocode fences, and tables.
   - Every core 要点 must include both `为什么需要它` and `直觉` lines.
   - **任何涉及计算、推导、或有固定执行流程的概念，必须给出可操作的步骤
     （`怎么用` 行）并在 `手把手算一遍` 里配一个带真实数字的完整算例**。
     直觉/比喻只能用来**辅助**理解，不能**替代**具体做法——只打比方不给步骤
     算笔记不合格。用户考试考的是"会算"，不是"听懂了个大概"。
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
