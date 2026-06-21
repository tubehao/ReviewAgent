# review-agent · 复习 agent

> 中文 (you are here) · [English](./README.en.md)

一个 Claude Code / Codex 双端兼容的 skill 包,帮你按章节复习课程:整理资料、引导学习、写侧重总结、出题批改。**面向中国大学生考前复习场景**(也适用任何需要按章节系统复习的内容)。

设计文档:`docs/superpowers/specs/2026-06-21-review-agent-design.md`
实现计划:`docs/superpowers/plans/2026-06-21-review-agent-mvp.md`

---

## 安装

**两步装好。**任选一种方式(把 `/Users/hguan/Desktop/复习agent` 换成你 clone 这个 repo 的实际路径)。

### 方式 A:符号链接(推荐,改源码立即生效)

```bash
ln -s /Users/hguan/Desktop/复习agent/review-agent ~/.claude/skills/review-agent
```

Codex 用户改成:

```bash
ln -s /Users/hguan/Desktop/复习agent/review-agent ~/.codex/skills/review-agent
```

### 方式 B:直接复制(快照,不会跟 repo 联动)

```bash
cp -R /Users/hguan/Desktop/复习agent/review-agent ~/.claude/skills/review-agent
```

### 用起来

进任何一个课程目录(把课件、讲稿、往年题丢到 `src/`),启动 Claude Code,然后:

```
/review-agent           ← 显式触发
开始复习                 ← 自然语言也行
学第 2 章                ← 直接说意图也行
```

第一次会出 onboarding 文案,之后会建 `.review-agent/state.json` 记录进度。

---

## 用法速查

| 你想做的 | 怎么说 |
|--------|------|
| 把 `src/` 里的资料整理好 | `/review-agent prep` 或 "开始准备" |
| 学第 N 章 | `learn ch02` 或 "学第 2 章" |
| 让 agent 写当前章节的总结 | `summary ch02` 或 "总结一下" |
| 按知识点聚合往年题 | `exam ch02` 或 "聚合往年题" |
| 出一份针对你薄弱点的模拟卷 | "出模拟卷" |
| 让 agent 给你做的卷子打分 | "批改" 或 "我写完了" |
| 跳过你已经懂的内容 | 编辑 `outline.md`,删掉那行(或加 `~~删除线~~`) |
| 标记某段难点 | 直接说"这里我没懂" / "再讲一次卷积",agent 会自动记录 |
| 关闭彩蛋 | 说"少废话" |
| 改考试日期 | 编辑 `.review-agent/state.json` 的 `exam_dates` |

---

## 这个工具会做什么

把它装到 Claude Code,在课程目录里启动,它会:

### 📂 自动整理资料
- 扫你扔在 `src/` 里的**课件 PDF、讲稿、录像转录、往年题、教学大纲**,自动识别每个文件属于哪一章
- 出**移动计划表**让你确认(永远不会在你说"是"之前动文件),确认前先把原始状态快照到 `src-snapshot-<时间戳>.json`,可回滚
- 按章节归档成 `chapter-01-*/raw/`、`chapter-02-*/raw/`、`exams/raw/`,无法分类的留在 `src/unclassified/`

### 🗂️ 自动写章节大纲
- 给每章生成 `outline.md`,分三档:`[重点]` / `[重要]` / `[了解]`
- 每个知识点都标注**来源**(出自哪份课件、哪一页),你想回头查能立刻找到
- **大纲是给你看也是给你改的** —— 你删的行、划掉的行就是你对掌握度的反馈,后续总结会跳过

### 📖 章节引导学习
- 自动把一章切成 **3-6 个学习段(segment)**,每段 ≤45 分钟,给出时间预算
- 每章和每个 segment 开始前,先用一段话讲清楚:
  - **是什么** —— 这个概念/章节在讲什么
  - **为什么引入** —— 为什么要学它、它解决什么问题
  - 不直接堆公式,先建立动机
- 学完一段写**笔记** `notes/0N-*.md`(单文件 ≤400 行),每个核心术语必须有两行:
  - **为什么需要它** —— 引入动机,不是定义
  - **直觉** —— 一句人话翻译,帮你绕过形式化定义
- 跨章节出现的同名概念**不重述,只链接**;独立大概念抽到 `concepts/<名字>.md` 集中维护

### ❓ 段尾小测
- 每段结束自动出 **3-5 道题**(选择 / 判断 / 简答 / 推导混合)
- 答案用 `<details>` 折叠,你先做再看
- 答错的题自动写进 `chapter-state.json.wrong_questions[]`,总结时会重点回顾

### 🔍 偷偷记录你卡在哪
- 你反复问同一个问题、要求展开某个概念、跳过去再回来 —— 这些信号会被记进 `implicit_difficulties[]`
- **你不用主动说"我没懂这里"**,agent 自己观察对话就知道
- 总结时这些点会被**加权放大**

### ✍️ 写"专属你"的章节总结
- 拿你**当前**的 `outline.md` 跟准备阶段的 `outline_baseline` 做 diff:
  - 你删掉的行 → 你说你会了 → **总结里完全不出现**
  - `~~划掉~~` 的行 → 跳过
  - 留下的行 + 隐式难点 + 错题 → **加权重点写**
- 总结分三段:**必须吃透的(高权重)** / **仍需巩固的(中权重)** / **快速回顾(低权重)**
- 每个高权重条目按这个结构展开:**是什么 / 为什么引入 → 直觉 → 核心公式 → 你踩过的坑(引用具体的难点记录)→ 巩固题 → 详见**
- 不重复你已经删掉的内容(信任你的判断)

### 📝 试题阶段
- **聚合往年题**:扫 `exams/raw/`,并行 fan-out 子代理给每道题打知识点标签,反向倒排到 `exams/by-topic/<知识点>.md`,入口在 `exams/index.md`
- **出模拟卷**:用 `implicit_difficulties + wrong_questions + [重点]` 加权挑靶心知识点,参照真题题型/难度分布,**LLM 当场写新题**(用 sha1 哈希校验,**绝不抄原题**),写到 `exams/mock-<章>-<日期>.md`
- **批改打分**:对照参考答案打分(客观题严格、主观题按要点),错题反向写回 `chapter-state.json.wrong_questions[]`,告诉你错得最多的概念该回到哪段笔记
- 索引 schema 见 `review-agent/schemas/exams-index.schema.json`

### 🥚 考试破防周彩蛋
- **不在平时打扰你**。仅在考试日期 ≤7 天("考试破防周")才会触发
- 30% 概率插入,每个 session 最多 2 个,只放在响应**末尾**(不影响内容连贯)
- 文案是网络上学生考前破防的经典梗(短句 + 一段长的视频文案),走"莫名其妙的贴脸鼓励"风格
- 嫌烦说一句**"少废话"**立即永久关闭
- 你可以在 `.review-agent/easter-eggs.user.md` 里加自己收藏的梗

### 💾 全程状态持久化
- 进度、偏好、难点记录、错题、彩蛋触发历史全部落盘到 `.review-agent/`
- 关掉会话明天继续,agent 直接读状态接着上次的位置
- 所有 JSON 文件都有 schema 校验,写入用 `tmp + rename` 原子写,断电不会损坏

### 🔄 三种交互方式,你随便挑
| 方式 | 例子 |
|------|------|
| **命令式** | `/review-agent prep`、`learn ch02`、`summary ch02` |
| **自然语言** | "开始复习"、"学第 2 章"、"我准备好下一段了"、"总结一下" |
| **不说话,直接改文件** | 编辑 `outline.md` 删行 / 改 `chapter-state.json` 的难点 |

---

## 核心逻辑

整个 skill 是一个**状态机 + 路由器**。LLM 不靠记忆,所有进度都落盘到 `.review-agent/`,每次响应前先读、响应后再写。

### 五阶段流水线

```
 src/ 资料堆           准备           学习             总结              试题
   ┌─┐               ┌──┐ outline   ┌──┐ notes      ┌──┐ summary      ┌──┐
   │ │  ── 分类 ──►  │  │ 三档      │  │ 小测       │  │ 加权侧重     │  │ 聚合 by-topic
   │ │  ── 归档 ──►  │  │ ──────►   │  │ 难点记录   │  │ ──────►      │  │ 模拟卷 + 批改
   └─┘               └──┘           └──┘            └──┘              └──┘
```

### 两条用户信号轨道

文件即接口 —— 你不用一直跟 agent 对话,直接改文件也是有效的信号:

| 信号类型 | 体现在 | agent 怎么用 |
|---------|--------|------------|
| **显式编辑**(高带宽) | `outline.md` 删行 / `~~划掉~~` | 总结时**完全跳过**这些条目 |
| **隐式信号**(低带宽) | 你重复问、被卡住、答错小题 | 写入 `chapter-state.json.implicit_difficulties[]` / `wrong_questions[]`,总结时**加权放大** |

### 状态文件

```
<课程目录>/
└── .review-agent/
    ├── state.json              # 全局:当前 phase、chapter、preferences、exam_dates
    └── chapter-XX/
        └── chapter-state.json  # 章节级:outline_baseline、implicit_difficulties、wrong_questions、easter_eggs_fired
```

JSON 都有 schema(`review-agent/schemas/`),每次写之前必校验。原子写入用 `tmp + rename` 防崩溃损坏。详见 `references/state-schema.md`。

### 路由 = 懒加载

`SKILL.md` 只有 64 行,只做 4 件事:读 state → 解析意图(subcommand / 自然语言 / 状态推断)→ 路由到对应 `references/phase-*.md` → 写回 state。每个 phase 的细节文档独立维护、按需加载,LLM 不用一次性把整个流程塞进 context。

```
review-agent/
├── SKILL.md                    # 路由器 + onboarding
├── references/
│   ├── phase-prep.md           # 准备阶段流程
│   ├── phase-learn.md          # 学习阶段流程
│   ├── phase-summary.md        # 总结阶段流程
│   ├── phase-exam.md           # 试题阶段(聚合 / 出卷 / 批改)
│   ├── easter-eggs.md          # 彩蛋触发规则 + 文案池
│   └── state-schema.md         # state 文件人读文档
├── schemas/                    # JSON schemas
│   ├── state.schema.json
│   ├── chapter-state.schema.json
│   ├── src-index.schema.json
│   └── exams-index.schema.json
└── assets/
    └── outline-template.md     # outline 三档模板
```

---

端到端手动验证清单见 `MANUAL-E2E.md`。要修改 skill 源码或跑测试,见 `pyproject.toml`。
