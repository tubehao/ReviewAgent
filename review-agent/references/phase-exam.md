# Phase: Exam

Entered when the user says `exam <ch>`、`出试题`、`聚合往年题`、`出模拟卷`、
`批改`，或在 summary-done 之后顺势"进入试题阶段"。三步：**聚合 → 出卷 →
打分**。每步独立可触发，也可以一气呵成跑完。

## Intent routing

读 `state.json` 与目标章节的 `chapter-state.json`，然后判断要做哪一步：

| 用户表述 | 走哪一步 | 前置条件 |
|---------|---------|---------|
| `聚合往年题` / "把往年题按知识点整理" | Step 1 | `exams/raw/` 非空 |
| `出模拟卷` / "出一份卷子" / `mock ch02` | Step 2 | `exams/by-topic/` 已存在；否则先跑 Step 1 |
| `批改` / `打分` / "我写完了" | Step 3 | 存在尚未批改的 `exams/mock-*.md` |
| `出试题`（笼统） | 缺什么补什么 | 先看有没有 by-topic，再决定 1 还是 2 |

设置 `state.current_phase = "exam"`，进入对应 step。

## Step 1: 聚合往年题（aggregate）

1. 扫 `exams/raw/`（递归），列出所有原题文件。若为空，提示用户把往年题放到
   `exams/raw/` 后再来，并退出。
2. **并行 fan-out subagent**：每份原题派一个子代理，提取每道题并打标签。
   子代理返回严格 JSON 数组，每个元素：

   ```json
   {
     "exam": "2023期末.md",
     "q_num": "3(2)",
     "type": "计算 | 选择 | 判断 | 简答 | 推导 | 证明",
     "concepts": ["卷积", "傅里叶变换"],
     "stem": "<原题题干，保留公式>",
     "answer": "<参考答案或要点；没有就留空>",
     "difficulty": "易 | 中 | 难",
     "stem_hash": "<sha1(去空白后的 stem)，16 位前缀>"
   }
   ```

   - `concepts` 必须来自目标章节 `outline.md` 里出现过的知识点（或新归纳出
     的、可写回 outline 的概念）。
   - `stem_hash` 用于后续 Step 2 防抄。
3. 合并所有子代理的结果，写到 `.review-agent/exams-index.json`（schema 见
   `schemas/exams-index.schema.json`，结构 = 上面 JSON 的数组）。原子写
   （tmp + rename）。
4. 按 `concepts` 反向倒排到 `exams/by-topic/<concept>.md`，每个文件结构：

   ```markdown
   # <concept> 往年题

   > 共 N 题 · 易 a · 中 b · 难 c

   ## 1. 2023 期末 · 第 3(2) 题（计算 · 难）
   <stem>

   <details><summary>参考答案</summary>

   <answer>

   </details>

   ---

   ## 2. 2022 期中 · 第 5 题（简答 · 中）
   ...
   ```

5. 写 `exams/index.md`：每个 concept 一行 `- [卷积](by-topic/卷积.md) — 7 题
   （易 1 · 中 4 · 难 2）`，按题数倒序。
6. 告诉用户：聚合完成、共 N 道题覆盖 M 个知识点、入口在 `exams/index.md`。
   问是否继续 Step 2 出模拟卷。
7. 设 `state.last_action = "exam-aggregated:<chapter>"`。

## Step 2: 出模拟卷（mock）

前置：`.review-agent/exams-index.json` 存在；否则先跑 Step 1。

1. 读取章节维度的三条信号（同 phase-summary）：
   - `chapter-state.json.implicit_difficulties`
   - `chapter-state.json.wrong_questions`
   - 当前 `outline.md` 的 `[重点]` 行
2. **薄弱知识点加权**：对每个 concept 计算
   `weight = 2 × |implicit_difficulties matching concept| + 3 × |wrong_questions matching concept| + 1 × 1{concept ∈ [重点]}`。
   取 weight 前 60% 的 concepts 作为出卷靶心。
3. **题型与难度分布**：参照 `exams/by-topic/<concept>.md` 里同 concept 真题
   的题型/难度比例（最近一份原题为主），凑出 8-12 道题。
4. **出题（LLM 当场写新题，不得抄）**：
   - 输入：靶心 concept、参照真题的题型/难度、用户的具体 implicit_difficulty /
     wrong_question 描述。
   - 输出：新题干 + 参考答案 + 命中考点 + 预计难度 + 预计用时。
   - **防抄**：每道新题计算 `sha1(去空白后的 stem)` 前 16 位，与
     `.review-agent/exams-index.json` 中所有 `stem_hash` 比对，命中即丢弃重出。
     同时检查与已生成新题之间不重复。
5. 写 `exams/mock-<chapter>-<YYYY-MM-DD>.md`。若同名已存在，追加 `-2`、`-3`，
   绝不覆盖。结构：

   ```markdown
   # 第 N 章 模拟卷（<日期>）

   > 预计用时 X 分钟 · 共 K 题 · 靶心知识点：A、B、C
   > 出题依据：implicit_difficulties N 条 + wrong_questions M 条 + [重点] K 条

   ## 1. （计算 · 中 · 8 分钟）
   <题干>

   <details><summary>参考答案 · 考点：卷积；参照 2023 期末 3(2)</summary>

   <答案 + 关键步骤>

   </details>

   ---

   ## 2. ...
   ```

6. 告诉用户：卷子已生成、路径、预计用时；提示"做完说『批改』"。
7. 设 `state.last_action = "exam-mock-generated:<chapter>:<date>"`。

**Token 成本护栏**：若靶心 concepts > 8 或预计生成 token > 50k，先报一行预估
让用户确认再开 fan-out。

## Step 3: 打分（grade）

1. 找到最近一份未批改的 `exams/mock-*.md`（不带 `-graded` 后缀）。
2. 让用户口述或粘贴答案，按题号对照参考答案打分：
   - 客观题（选择/判断/填空）：严格匹配。
   - 主观题（简答/计算/推导/证明）：按要点给分，分项写明扣分原因。
3. 写 `exams/mock-<chapter>-<日期>-graded.md`：在原文件基础上每题加
   `> 你的答案 / 得分 / 评语` 块，最后一段写总分、命中率、错题靶心总结。
4. 对每道错题，追加一条到 `chapter-state.json.wrong_questions`：

   ```json
   {
     "segment": null,
     "q_ref": "exams/mock-<chapter>-<日期>.md#Q3",
     "user_answer": "<用户答案摘要>",
     "correct": false,
     "source": "mock-<日期>"
   }
   ```

5. 给用户一段反馈：错的最多的 concept 是哪个，建议回到哪段 notes 或哪个
   by-topic 文件强化；问是否要再出一份新模拟卷。
6. 设 `state.last_action = "exam-graded:<chapter>:<日期>"`；若当章 phase 仍是
   `summary-done`，保持不变（试题阶段不回退章节进度）。

## State updates summary

无论走到哪一步，统一规则：

- 进入时：`state.current_phase = "exam"`、`state.current_chapter = <N>`。
- 每步结束写一个差异化的 `state.last_action`（见各 step 末尾）。
- 用户说"退出试题阶段" / "回到 idle" → `state.current_phase = "idle"`。
- 不修改 `chapter-state.json.phase`（章节本身的进度由学习/总结控制）。

## Safety & hygiene

- **绝不覆盖**已存在的 `mock-*.md` 或 `*-graded.md`；命名冲突就加后缀。
- **不抄真题**：新题 stem 的 sha1 哈希必须与 `exams-index.json` 全表 + 当前
  批次内已生成题目都不冲突，否则丢弃重出。
- **原子写**：所有 JSON 与 .md 文件用 tmp + rename。
- **空目录早退**：`exams/raw/` 为空时不要凭空编题，告诉用户先放原题。

## Easter egg hook

与 phase-learn / phase-summary 同款：响应主体生成后、发送前评估
`references/easter-eggs.md` 规则；命中则在响应末尾追加，写入
`chapter-state.json.easter_eggs_fired[]`。
