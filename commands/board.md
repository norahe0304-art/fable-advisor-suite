---
description: 打开车道监控面板（localhost:4747，幂等启动）
---

启动车道监控面板并在浏览器打开：

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/board-server"
```

运行后向用户确认面板地址（默认 http://localhost:4747，可用环境变量
`FABLE_BOARD_PORT` 改端口）。若当前会话已有车道在跑，提醒用户板上应已亮起。
