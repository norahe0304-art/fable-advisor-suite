# fable-advisor-suite

**Fable 当建筑师、跨厂商车道搬砖、localhost 面板看战局——一次安装的完整体系。**

主会话跑 Claude 最强模型（Fable），只做判断：写 spec、路由、验收。打字外包给
便宜车道——Grok 4.5（grok CLI）和 GPT-5.5（codex CLI）。每条车道派出即亮上
`localhost:4747` 的监控面板；两条 CLI 车道都不可用时，Claude 家族举手协议兜底。

```
┌─ 执行系统（orchestration 教义 + 三条车道）─────────────┐
│  grok-implementer   默认车道，spec 完全确定的活          │
│  codex-implementer  第二实现/赛马车道，正确性攸关时       │
│  claude-lane        兜底车道，举手协议（本 suite 原创）   │
│  fable-advisor      只读顾问，架构决策前 300 字判决       │
└──────────────────┬──────────────────────────────────┘
                   │ SubagentStart/Stop hook（天然接缝，零耦合）
┌─ 观测系统（本 suite 原创）─────────────────────────────┐
│  lane board         localhost:4747 实时车道面板          │
│  lane-protocol      语义状态铁律：状态变化而面板未更新    │
│                     = 战场失明                          │
└─────────────────────────────────────────────────────┘
```

## 安装

```
/plugin marketplace add norahe0304-art/fable-advisor-suite
/plugin install fable-suite@fable-advisor-suite
```

装完跑一次体检：

```
/fable-suite:lanes-doctor
```

它会检查两条 CLI 车道的安装与登录状态，缺什么给什么的指引。CLI 车道需要
你自己的账号（这是唯一无法打包的东西）：

- **Grok 车道**：安装 [grok CLI](https://x.ai/cli)，`grok login`
- **Codex 车道**：安装 codex CLI，`codex login`

打开面板：

```
/fable-suite:board
```

## 组成

| 目录 | 内容 | 来源 |
|---|---|---|
| `agents/` | grok-implementer · codex-implementer · fable-advisor | vendored, [DannyMac180/fable-advisor](https://github.com/DannyMac180/fable-advisor) (MIT) |
| `skills/orchestration/` | 建筑师路由教义（成本纪律 / spec 五件套 / 验收标准） | vendored, 同上 |
| `skills/lane-protocol/` | 面板语义状态铁律 | 原创 |
| `skills/claude-lane/` | 举手协议 + STATE.md 接力判例（兜底车道） | 原创 |
| `board/` + `scripts/` | 车道监控面板 + hook 自动登记 + lane 写入口 | 原创 |
| `commands/` | `/fable-suite:board` · `/fable-suite:lanes-doctor` | 原创 |

运行时数据住 `~/.fable-advisor/board/lanes.json`（插件升级不丢数据）。
面板端口默认 4747，环境变量 `FABLE_BOARD_PORT` 可改。

## 已装过 DannyMac180/fable-advisor 的用户

本 suite 已 vendor 其全部车道，二者并存会出现重复 agent。先卸载再装：

```
/plugin uninstall fable-advisor@fable-advisor
```

若 `~/.claude/settings.json` 里有手工挂的 SubagentStart/Stop hook 指向旧的
`~/.fable-advisor/bin/fable-lane-hook`，删掉——插件的 hooks.json 已接管，
留着会双写。

## Credit

Orchestration lanes based on [DannyMac180/fable-advisor](https://github.com/DannyMac180/fable-advisor)
by Dan McAteer (MIT). Board, lane-protocol, and claude-lane hand-raise protocol
are original work. See [LICENSE](LICENSE).
