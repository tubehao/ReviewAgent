# 复习 Agent 设计文档

**日期**：2026-06-21
**状态**：设计阶段（已通过用户多轮确认）
**部署形态**：Claude Code + Codex 双端兼容的 skills 包
**架构方案**：主 skill + reference 文档（按需加载）

---

## 1. 目标与范围

辅助大学生在考前 / 期末用结构化方式复习一门课程，涵盖五个阶段：

1. **准备**：扫描散乱资料、分章归档、生成重点 outline
2. **学习**：分段引导，写笔记 + 出小题，跨概念互联
3. **彩蛋**：考试破防周风格的违和感小桥段，可关可自定义
4. **总结**：根据用户编辑 outline + 隐式难点写侧重总结
5. **试题**：按知识点聚合历年题 + 生成模拟卷

**MVP 实现范围**：阶段 1（准备）、2（学习）、4（总结）。阶段 3、5 在设计中保留完整出口，实现存档到后续版本。

---

## 2. 总体架构

### 2.1 Skill 包结构（开发产物）

```
review-agent/
├── SKILL.md                      # 主 skill，路由器（< 100 行）
├── references/
│   ├── phase-prep.md             # 准备阶段流程
│   ├── phase-learn.md            # 学习阶段流程
│   ├── phase-summary.md          # 总结阶段流程
│   ├── phase-exam.md             # 试题阶段（MVP 占位）
│   ├── easter-eggs.md            # 彩蛋触发表 + 文案池
│   └── state-schema.md           # state.json 字段规范
└── assets/
    └── outline-template.md       # outline.md 初始模板
```

主 SKILL.md 常驻 context，必须短。详细阶段流程下推到 references/，按需 Read。

### 2.2 用户课程工作区（运行时产生）

```
<course-root>/
├── src/
│   └── unclassified/             # 仅放无法判定归属的文件
├── exams/
│   └── raw/                      # 跨章的往年题原件
├── syllabus.md                   # 若用户提供了大纲，落在此
├── chapter-01-<slug>/
│   ├── raw/
│   │   ├── slides/               # 课件
│   │   ├── transcripts/          # 讲稿/转录
│   │   ├── misc/
│   │   └── manifest.md           # 来源 + 摘要 + hash
│   ├── outline.md                # 重点清单，三档前缀，用户可编辑
│   ├── plan.md                   # 学习计划，分段 + 预估时间
│   ├── notes/
│   │   └── 0N-<段标题>.md
│   ├── concepts/
│   │   └── <大概念>.md           # 跨段引用的大概念
│   ├── quizzes/
│   │   └── 0N-<段>.md
│   ├── summary.md
│   └── chapter-state.json
└── .review-agent/
    ├── state.json                # 全局进度
    ├── src-index.json            # src 扫描结果 + 移动记录（含回滚信息）
    ├── src-snapshot-<ts>.json    # 移动前快照
    ├── session.log               # 对话关键事件
    └── easter-eggs.user.md       # 用户自定义彩蛋
```

### 2.3 关键约定

- **outline.md 三档前缀**：`[重点]` / `[重要]` / `[了解]`。用户删行 = 已掌握，加 `~~删除线~~` = 跳过。
- **outline 基线**：准备阶段生成 outline.md 后，同时把内容 hash + 原始行列表存到 `chapter-state.json.outline_baseline`，用于后续 diff。
- **chapter-state.json**：含 `outline_baseline`、`implicit_difficulties[]`、`wrong_questions[]`、`completed_segments[]`、`easter_eggs_fired[]`、`outline_edits[]`、`phase`。
- **state.json 顶层**：`current_chapter`、`current_phase`、`current_segment`、`preferences`、`chapters[]`、`exam_dates{}`（map：科目名 → ISO 日期，用户在对话中提到考试日期时 agent 主动追加）。详细 schema 见 `references/state-schema.md`。
- **输出语言**：随资料语言自适应。
- **文件移动是不可逆操作**：必须用户显式确认才执行，先写快照。

---

## 3. 主 Skill 路由（SKILL.md）

### 3.1 触发方式

- Claude Code：`/review-agent` 或自然语言（"开始复习"）
- Codex：通过 AGENTS.md 引用，或显式调用
- 子命令：`prep` / `learn <ch>` / `summary <ch>` / `exam <ch>`

### 3.2 路由流程

1. **读 state**：`.review-agent/state.json`。不存在 → onboarding；存在 → 解析 `current_chapter / current_phase / last_action`。
2. **解析意图**（优先级）：
   1. 显式参数（`prep` / `learn ch01` ...）→ 直接路由
   2. 自然语言关键词（准备/学第N章/总结/出题）
   3. 都没有 → 基于 state 推断并询问继续
3. **加载对应 reference**：`phase-prep.md` / `phase-learn.md` / `phase-summary.md` / `phase-exam.md`
4. **结束更新 state**：`last_action` 和时间戳

### 3.3 Onboarding 文案（首次使用输出）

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

### 3.4 偏好开关

- `preferences.easter_eggs = true|false`（默认 true）
- `preferences.verbosity = high|normal|low`
- 用户说"少废话""别贫" → 自动关闭彩蛋
- 用户说"撤销""回滚移动" → 查 `src-index.json` 最近一次移动记录，反向执行

---

## 4. 准备阶段（phase-prep.md）

四步 checkpoint，每步用户可中断。

### Step 1：扫描 src/ 建索引

- 递归列 `src/`，跳过 `.review-agent/` 和 `chapter-*/`。
- 文件类型判定（规则优先 → LLM 兜底）：
  - 关键词：`slide|课件|lecture|讲义` → **课件**
  - `真题|试题|exam|期末|期中|past` → **往年题**
  - `大纲|syllabus|outline|教学计划` → **大纲**
  - `讲稿|transcript|字幕|录像` → **讲稿/转录**
  - 规则不命中 → Read 前 2 页/前 2000 字让 LLM 判定
- 写 `.review-agent/src-index.json`：`{file, type, size, hash, status: "pending"}`
- 输出汇总并询问继续

### Step 2：确定分章骨架

按优先级：

1. 有大纲文件 → Read 大纲，抽章节列表，落 `state.json.chapters`
2. 课件文件名含章号（如 `第3讲-反向传播.pdf`）→ 按文件名聚类，用户确认
3. 都没有 → LLM 摘要聚类，**必须用户确认**才落盘

结果写入 `state.json.chapters = [{id, title, source}]`。

### Step 3：移动计划并确认

- 对每个文件匹配章节：
  - 课件/讲稿/转录 → 单章 `chapter-XX/raw/<类型>/`
  - 往年题 → `exams/raw/`
  - 大纲 → `<course-root>/syllabus.md`
  - 无把握 → `src/unclassified/`
- 生成移动计划表（Markdown 表格），列出 源文件 / 目标位置 / 类型 / 把握度
- **用户回复"确认"才执行**；可单独否决某行
- 执行前写 `.review-agent/src-snapshot-<ts>.json`
- 执行：建目录、移动、写每章 `raw/manifest.md`（来源 + 1-2 句摘要 + hash）
- 同名冲突加后缀 `-2`，不覆盖

### Step 4：分章生成 outline.md（并行子 agent）

- 对每个 `chapter-XX/` dispatch 一个子 agent：
  > Read 本章 `raw/` 下所有文件，按"重点 / 重要 / 了解"三档列知识点。每条格式：
  > `[重点] <知识点名称> — <一句话说明> — 来源：raw/slides/讲义w3.pdf §2.3`
  > 输出到 `chapter-XX/outline.md`，遵守模板 `assets/outline-template.md`。
- 子 agent 之间无依赖，全并行（一条消息里 dispatch N 个）
- 主 agent 写每章 `chapter-state.json` 初始值，汇总给用户

---

## 5. 学习阶段（phase-learn.md）

三层循环：章 → 段 → 对话。

### Step 1：章开场

- 读 `outline.md` 和 `chapter-state.json`
- 过滤用户删除/划掉的行 → 本次要学的重点集
- LLM 切成 3-6 个**学习段**，估时（重点 10-15min / 重要 5-8min / 了解 2-3min，每段 ≤ 45min）
- 写 `chapter-XX/plan.md`，文件**顶部必须包含**：
  - **本章在讲什么**：一段话（≤ 80 字），用大白话讲整章解决什么问题
  - **为什么要学这章**：一段话（≤ 80 字），讲它在课程里的位置、解决了前面什么遗留问题、为后面铺垫什么
  - 然后才是分段计划
- 给用户看计划摘要并确认
- 更新 `state.json.current_phase = "learn" / current_segment = 1`

### Step 2：段内笔记生成

进入某段时，先**开段引子**（output 给用户、同时写到笔记顶部）：
- **这一段在讲什么**：1-2 句
- **为什么要引入这些概念**：1-2 句，讲清这段的概念是为解决什么问题而来——不是只罗列术语

然后创建 `chapter-XX/notes/0N-<段标题>.md`，结构固定：

```markdown
# 段 N：<标题>

## 这一段在讲什么
<1-2 句>

## 为什么引入这些概念
<1-2 句，讲动机：解决了什么问题、和前面什么概念衔接>

> 学完这段你应该能回答：<2-3 个问题>

## 核心要点
- **<术语>**
  - 为什么需要它：<1 句，引入动机>
  - 定义：<一句话>
  - 直觉：<比喻或图景>
  - 与之前的关系：<引用 link>
  - 来源：raw/slides/xxx §3
- ...

## 易错点
- ...

## 与本章其他概念的联系
- ...
```

**术语处理策略**：

- 之前章节出现过 → 加一行 `> 之前在 [chapter-01/notes/02.md](...) 介绍过，简而言之：xxx`，**不重述**
- 之前没有但属跨章节大概念 → 创建/追加 `chapter-XX/concepts/<概念>.md`，本笔记里只引用
- 小点 → 原地展开 2-3 行

**强制约束**：
- 单文件 ≤ 400 行
- 避免连续 4 行以上纯文字，多用项目符号、伪代码块、表格
- 每个核心要点必须有"为什么需要它"和"直觉"两行
- "这一段在讲什么"和"为什么引入这些概念"两节不可省略，且必须用大白话，不能堆砌术语

**输出**：笔记路径 + 顶部清单 + 提示"看完笔记可以问我任何问题，准备好说『下一步』我出几道题"。

### Step 3：段内对话与隐式追踪

- 用户提问 → 解答；涉及旧概念时**附路径而非重述**
- **隐式难点追踪**：触发信号 → 追加到 `chapter-state.json.implicit_difficulties`：
  - 连续追问同一概念 ≥ 2 次
  - 用户说"我没懂"
  - 把同一术语用错
  - 答错相关 quiz

  记录格式：`{concept, signal, segment, ts}`
- 用户说"这点我懂了" → 询问是否从 outline 删除
- 用户说"下一步" / "出题" → 进入 Step 4

### Step 4：段末小测

- 在 `chapter-XX/quizzes/0N-<段>.md` 生成 3-5 道题：
  - 题型混合：填空 1、概念辨析 1、计算/推导 1、应用 1
  - 切中本段重点 + 本段 `implicit_difficulties` 中的概念
  - 文件结构：题面在前，`<details>` 折叠答案在后
- 用户答完口头给答案 → agent 批改 → 错题写入 `chapter-state.json.wrong_questions`
- 段结束更新 `completed_segments`，提示下一段或暂停

### Step 5：彩蛋钩子

每次响应**末尾**（Step 2/3/4 都加），按 `references/easter-eggs.md` 规则判定是否输出。详见第 7 节。

---

## 6. 总结阶段（phase-summary.md）

### Step 1：读三份证据

- `outline.md`（用户最新版本）vs 原始版本 diff：
  - 被删/划掉 = 用户已掌握
  - 保留 = 需总结涵盖
  - 用户新增 = 用户主动标注的重点
- `chapter-state.json.implicit_difficulties` = agent 观察的难点
- `chapter-state.json.wrong_questions` = 客观薄弱点

### Step 2：合并优先级

合并为侧重表，每条带权重（高 / 中 / 跳过）。隐式难点 + 错题命中的优先级最高。

### Step 3：生成 summary.md

```
# 第 N 章 复习总结

## 一句话本章讲什么
<30 字>

## 必须吃透的（高权重）
### <概念>
- 直觉：<3 行>
- 核心公式：<伪代码>
- 你踩过的坑：<引用 chapter-state.json 中的具体难点>
- 巩固题：<1 题，链接 quizzes/>
- 详见：[notes/0N.md#anchor](...)

## 仍需巩固的（中权重）
- **<概念>**：<2 行>，详见 [...](...)

## 一图流（可选）
<ASCII 或 mermaid 把高权重概念串起来>

## 与下一章的衔接
<下一章会用到本章哪些概念，1-2 句>
```

**约束**：
- 不复述用户已删除的行
- 高权重条目必须引用至少一个"用户踩过的坑"
- 中权重一句话带过 + 链接；低权重不出现

### Step 4：交还修改权

输出路径 + 改进选项：
- 直接读
- 觉得权重不对 → 改 summary.md，下次自动调整
- 说"再深入讲讲 X" → 本对话展开
- 说"进入试题阶段" → 下一步

更新 `chapter-state.json.phase = "summary-done"`，`state.json.chapters[N].completion = 1.0`。

### Step 5：试题阶段引线

summary.md 末尾追加"下一步：试题"小节，MVP 阶段输出"功能开发中"。

---

## 7. 彩蛋系统（easter-eggs.md）

### 7.1 触发

**唯一内置触发**：考试破防周——用户在对话/state 中提到考试日期 + 距离 ≤ 7 天。

**位置**：响应**末尾**。空一行后裸丢一句，不解释、不收尾、不加 emoji。

**风格**：贴脸、突兀、廉价。违和感本身是笑点，不要写得文采斐然。

### 7.2 内置文案池

```yaml
# 短梗（一行，≤ 12 字）
- 一章没看。
- 我草。怎么nm上个大学这么多事儿？
- 热带风味。
- 这腻，这不好吃这东西。
- 你要是想考个80多分，85以上，那你都得冲着100分复习。

# 长梗（多行，原样输出，不重排）
- |
  因为我发现，一边看球，一边看书，效率挺高的。
  一直看球吧，看着看着就困了，没劲。
  看着一会儿半天进不了球，0比0，两边在那捣。也没意思。
  你看着没意思吧，看两眼书。
  看书看两眼，书也没意思...看不懂。再看个球。
  这就是良性循环。
```

### 7.3 抽取规则

- 触发后掷骰子（~30% 命中）才输出，避免每条响应都挂尾
- 命中后：短梗 80% / 长梗 20%
- 同一 session 不重复同一句
- 长梗每 session 最多 1 次
- 每 session 总命中上限 2 次

### 7.4 用户自定义

- `<course-root>/.review-agent/easter-eggs.user.md`，格式：
  ```
  ## 触发：<自然语言描述>
  - 文案1
  - 文案2
  ```
- 用户池与内置池**混合随机抽**，不分优先级

### 7.5 开关

- `preferences.easter_eggs = true | false`（默认 true）
- 用户说"少废话""别贫" → 自动 false，回复"知道了"
- 用户说"再来一句""不够" → 临时把概率拉满，下一条响应必触发

---

## 8. 试题阶段（phase-exam.md，MVP 不实现）

### 8.1 按知识点聚合往年题

- 扫描 `exams/raw/`
- 子 agent 并行处理每份试卷，对每题判考点（可多个）
- 标准化 JSON：`{exam, q_num, type, concepts, stem, answer}`
- 合并后写 `exams/by-topic/<知识点>.md`，建 `exams/index.md`

### 8.2 模拟卷生成

1. 取材：`chapter-state.json` 中难点 + 错题，按权重排 Top N
2. 找参照：`exams/by-topic/` 相关知识点下的历年题作为风格参照
3. 生成：LLM 仿写，约束不抄历年题（hash 比对），但题型/难度/分布对齐
4. 输出 `exams/mock-<日期>.md`：每题标注考点、参照题、难度、时长

### 8.3 批改回环

用户口头给答案 → agent 批改 → 错题写回 `chapter-state.json.wrong_questions` → 提示回相应章节复习。

### 8.4 MVP 占位

phase-exam.md 在 MVP 输出："试题阶段正在开发中。当前可手动浏览 `exams/raw/` 下的原题。"

---

## 9. 双端兼容实现要点

- skills 文件用纯 markdown，Claude Code 和 Codex 都能装载
- Claude Code：放 `~/.claude/skills/review-agent/`
- Codex：放 `~/.codex/skills/review-agent/` 或项目 `AGENTS.md` 中引用
- 文件操作（Read / Write / Edit）和子 agent dispatch 在两端的工具名不同，但行为对应——SKILL.md 用"读文件 / 写文件 / 派发子 agent"等中性表述，不绑特定工具名
- 状态全部落文件（state.json / chapter-state.json），不依赖运行时 session

---

## 10. MVP 实现范围

**实现**：
- SKILL.md 路由 + onboarding
- references/phase-prep.md（完整四步）
- references/phase-learn.md（完整五步）
- references/phase-summary.md（完整四步 + 引线）
- references/easter-eggs.md（完整规则 + 内置池）
- references/state-schema.md（完整 schema）
- assets/outline-template.md

**存档（不实现，只留接口）**：
- references/phase-exam.md：MVP 输出占位说明

**验收标准**：
- 用户能从空目录 + 一堆资料开始，跑完一章的"准备 → 学习 → 总结"全流程
- 文件结构与本设计一致
- outline 编辑能影响总结侧重
- 彩蛋在用户提到考试日期且 ≤ 7 天后能在响应末尾偶现，开关有效
