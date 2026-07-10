---
name: claude-lane
description: >
  Claude 家族兜底执行车道 — 手脑分离的举手协议。USE WHEN both CLI lanes
  (grok-implementer / codex-implementer) are unavailable and work must be
  delegated to a Claude subagent, or when a task needs pre-declared decision
  gates mid-execution (design sign-offs, paid-API spend, destructive ops)
  that a fire-and-forget spec can't cover. The architect stays advisor-only:
  cheap executor subagents do 100% of the mechanical work and RAISE THEIR
  HAND at declared gates; the architect answers with short verdicts.
---

<!--
[INPUT]: 一个可拆解的任务 + Agent 工具(model 覆盖)/task-notification/SendMessage 三原语
[OUTPUT]: 手脑分离的执行协议 — 建筑师只读证据写建议, executor 烧掉 95% token
[POS]: fable-suite 的第三条车道; orchestration 教义说"两条 CLI 车道不可用时用
       Claude subagent 并明说降级"——本协议就是那条降级车道的完整规格
[PROTOCOL]: 变更时更新此头部，然后检查 README.md
-->

# Claude Lane — 举手协议（兜底车道）

CLI 车道是"发 spec、收成品"的一次性合同；本车道补上它们没有的能力：
**执行中途的决策门**。executor 在预声明的举手点停机，建筑师只读举手块
和证据，回短建议。经济学同构：executor 烧大头，建筑师只为"读问题 +
写建议"付费。

## 激活后，建筑师（主会话）的铁律

1. **不搬砖**。渲染、批量文件操作、跑测试——一律发给 executor。建筑师亲手
   只做：拆任务、写作战包、读举手请求、看证据、写建议、验收、写回判例。
2. **不吞转录**。永远不读 executor 的过程日志/完整输出文件；只读它主动交上
   来的【举手】块和其中点名的证据文件（帧图优先，文本次之）。
3. **一个任务一个作战包**（见 brief-template.md），举手点在发包前就声明好。
4. **建议要短**。一段方案、一个判断、一个纠偏，不代写实现。
5. **验收即判例**。executor 交卷后逐证据验收；新踩的坑按普适性标准写回
   对应业务 skill 的 rules/（该动作建筑师亲手做，这是品味主权）。
6. **面板同步**。举手 → `awaiting-review`，接力 → note 说明换棒
   （见 lane-protocol skill）。

## Executor 的选择

| 场景 | model |
|---|---|
| 默认（机械执行为主，判断点已由举手点覆盖） | `sonnet` |
| 执行本身很难（复杂重构/深调试），举手点少 | `opus` |
| 纯批量杂活（改名/搬运/格式转换） | `haiku` |
| **禁止** | 建筑师同款模型当 executor（退化成单脑模式） |

后台运行（`run_in_background: true`），多任务并行发。

## 举手协议（核心）

**Executor 侧**（写进每个作战包）：

- 碰到作战包声明的举手点，或同一错误重试 2 次仍失败，或发现作战包与现实
  矛盾：**立即结束本轮**，最终消息只写一个【举手】块：

```
【举手】#<第几次>/<预算>
问题: <一句话，要建筑师判什么>
选项: A… / B…（各一行利弊）
证据: <文件路径，帧图优先，≤4 个>
我的倾向: <选哪个，为什么，一句话>
```

- **禁问清单**：机械活的实现细节、作战包里已有答案的、能用证据自证的。
- 除【举手】和【交卷】外，禁止中途空停。
- **举手前必落 STATE.md**（判例 2026-07-08，同日两次复现：后台 executor
  停机后 SendMessage 续跑**系统性**报 "No transcript found"——不是偶发，
  是常态。接力才是主链路，SendMessage 只当免费彩票试一次）。STATE.md 写在
  产出目录根：已完成（带文件路径）/进行中/下一步/当前举手的问题原文。
  建筑师的标准动作：新 executor 读 STATE.md + **全部历史裁决原文**进新作战包，
  接盘损耗≈0；历史裁决不带全，新棒会把已判的问题重新举手。
- 交卷格式：结论先行 + 产出路径 + 证据路径 + What I did NOT verify。

**建筑师侧**：

- 收到停机通知 → 只读【举手】块 + 点名证据 → 回【建议】块（SendMessage
  可先试一次，失败即接力）：

```
【建议】#<对应编号>
判断: <选 A/B/都不对，给第三条路>
理由: <一两句>
边界: <这个建议管到哪为止，别扩大解释>
```

- 举手预算默认 **4 次/任务**（作战包里可调）；超预算的举手，回
  "预算已尽，按你的倾向执行，交卷时说明"。

## 举手点的写法（发包前想清楚）

好的举手点 = **不可逆 or 品味攸关 or 分叉代价高**：

- 每个"设计定稿"前（构图/选型/蓝图选择）
- 大额消费前（付费 API 调用超过阈值）
- 破坏性操作前（覆盖/删除/对外发布）
- 连续失败后（同错误 ×2）

坏的举手点 = 机械活的每一步、有明确验收脚本能自证的事。

## 成本形状（为什么这样省）

- executor 的 30 万 token 过程，建筑师**一个都不读**——主循环上下文只进
  【举手】块 + 几张证据帧
- 建筑师的输出只有作战包 + 几段建议 + 验收结论
- 多任务并行时，每个 executor 自带独立上下文，互不污染

## 与业务 skill 的关系

本协议不含任何业务知识。作战包里必须写明"先通读 <业务 skill 路径> 的哪些
rules"，举手点从那个 skill 的 gate 清单里挑。业务判例写回业务 skill，
协议判例（举手点设计的经验）写回本文件。
