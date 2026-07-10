---
name: lane-protocol
description: >
  车道面板协议 — 建筑师对战局可观测性的职责。USE WHEN delegating work to any
  implementation lane (grok-implementer / codex-implementer / claude subagent),
  when a lane finishes and awaits review, when a lane gets blocked, or at
  session start if lanes will be spawned. Covers when to write semantic lane
  status (awaiting-review / blocked) and human-readable notes to the board.
---

<!--
[INPUT]: SubagentStart/Stop hook 的自动登记 + scripts/lane 手动写入口
[OUTPUT]: 面板语义完整性 — 用户随时看懂什么车道在推进什么、卡在哪、等谁验收
[POS]: fable-suite 的观测教义; 与 orchestration skill (路由教义) 正交互补
[PROTOCOL]: 变更时更新此头部，然后检查 README.md
-->

# Lane Protocol — 面板是用户看战局的唯一窗口

**铁律：状态变化而面板未更新 = 战场失明。**

hook 自动登记只知道两件事：车道开了、车道停了。它不知道停下来是交卷了、
举手了、还是撞墙了。**语义状态和人话 note 是建筑师（主会话）的职责**，
不是 hook 的。

## 分工

| 谁 | 写什么 | 何时 |
|---|---|---|
| hook（自动） | running / done、占位标题、末句摘要 | 派出即上板、停机即翻 done |
| 建筑师（手动） | awaiting-review / blocked / killed、人话 note、真实标题 | 状态语义变化的当下 |

## 建筑师的手动写入时机

用本插件 `scripts/lane` 写入（路径：本 skill 所在插件根目录下的 `scripts/lane`）：

```bash
<plugin>/scripts/lane --id <slug> --project "<项目>" --title "<任务>" \
  --model <grok|codex|claude|fable> --status <状态> --note "<一句话进展>"
```

必须手动更新的四个时刻：

1. **发包前登记**：派车道前先 `--status running` 登记（3 分钟内 hook 的
   Start 事件会自动认领这条登记，不会重复建行）。标题写人能看懂的任务名，
   不是 agent id。
2. **车道举手 / 等验收**：`--status awaiting-review --note "<等判什么>"`
3. **车道受阻**：`--status blocked --note "<卡在哪，等什么>"`
4. **手动终止**：`--status killed --note "<为什么杀>"`

note 永远写人话——用户扫一眼就知道进展，不是日志摘录。

## 面板操作

- 开面板：`/fable-suite:board`（幂等，已在跑只开浏览器）
- 数据住 `~/.fable-advisor/board/lanes.json`，原子写，手动改也安全
- session 开始若准备派车道，先确保面板在线
