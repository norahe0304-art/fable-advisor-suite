---
description: 体检三条车道的前置条件（grok CLI / codex CLI / 面板），缺什么给什么的安装指引
---

对 fable-suite 的运行前提做一次完整体检，逐项执行并汇总成一张状态表：

1. **Grok 车道**：`command -v grok && grok --version && grok models 2>&1 | head -2`
   - 未安装 → 指引 https://x.ai/cli
   - 未登录 → 指引 `grok login`
2. **Codex 车道**：`command -v codex && codex --version`
   - 未安装 → 指引 `npm i -g @openai/codex` 或 https://github.com/openai/codex
   - 登录状态：`codex login status 2>&1 | head -2`（未登录 → `codex login`）
3. **面板**：`lsof -nP -i :${FABLE_BOARD_PORT:-4747} | head -2` 看服务是否在跑；
   `ls ~/.fable-advisor/board/lanes.json` 看数据目录是否就绪（不在跑不算故障，
   `/fable-suite:board` 随时可起）。
4. **兜底车道**：无需检查——Claude 家族 executor 永远可用（见 claude-lane skill）。

输出格式：每条车道一行 ✅/❌ + 一句话状态；有 ❌ 的给出修复命令。
两条 CLI 车道都 ❌ 时明确告知：委派会降级到 claude-lane 举手协议，
教义要求在报告中明说降级，不会静默顶替。
