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
2. Check session counter — session ≈ chapter session; switching chapters resets the cap. The counter source is the length of `chapter-state.json.easter_eggs_fired`. If already fired ≥ 2 times this session, stop.
3. Roll a ~30% chance. If it fails, stop.
4. Otherwise sample one entry — 80% from `pool.short`, 20% from `pool.long`.
5. Merge with user pool from `<course-root>/.review-agent/easter-eggs.user.md`
   (if it exists). User entries and built-in entries are mixed uniformly,
   no priority. Long entries from either source count toward the same
   "1 long per session" cap.
6. Append to the response **at the very end (响应末尾)**, after an empty line.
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
