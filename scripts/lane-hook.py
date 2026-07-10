#!/usr/bin/env python3
# ============================================================
# lane-hook — Claude Code hook 自动登记器 (fable-suite)
# SubagentStart: 3 分钟内的手动登记车道认领 agent_id（去重）,
#                否则新建占位行（agent_type 当 model）
# SubagentStop:  按 agent_id 找到车道 → 回填 background_tasks
#                里的任务描述 + 最后发言摘要 → 翻 done
# 原始事件留底 hook-events.jsonl；永远 exit 0 不阻塞主流程
# ============================================================
import json
import os
import sys
from datetime import datetime

HOME = os.path.expanduser("~/.fable-advisor")
BOARD = os.path.join(HOME, "board", "lanes.json")
DEBUG = os.path.join(HOME, "hook-events.jsonl")
CLAIM_WINDOW_MIN = 3  # 手动登记后几分钟内的 Start 事件视为同一车道


def now_stamp():
    return datetime.now().isoformat(timespec="minutes")


def lane_model(agent_type):
    # agent_type → 面板 model 短名：车道显示厂商，Claude 家族杂役统一显示 claude
    t = (agent_type or "").lower()
    for m in ("grok", "codex", "fable", "opus", "sonnet", "haiku"):
        if m in t:
            return m
    return "claude" if t in ("general-purpose", "claude", "explore", "plan") else (agent_type or "agent")


def load():
    if os.path.exists(BOARD):
        with open(BOARD) as f:
            return json.load(f)
    return {"lanes": []}


def save(data):
    tmp = BOARD + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, BOARD)


def minutes_since(stamp):
    try:
        return (datetime.now() - datetime.fromisoformat(stamp)).total_seconds() / 60
    except (ValueError, TypeError):
        return 9e9  # 解析不了（含旧格式/脏数据）= 视为过期，绝不误认领


def main():
    payload = json.loads(sys.stdin.read())
    event = (sys.argv[1] if len(sys.argv) > 1 else payload.get("hook_event_name", "")) or ""
    os.makedirs(os.path.dirname(BOARD), exist_ok=True)
    with open(DEBUG, "a") as f:
        f.write(json.dumps({"event": event, "payload": payload}, ensure_ascii=False) + "\n")

    agent_id = payload.get("agent_id", "")
    if not agent_id:
        return
    data = load()
    now = now_stamp()
    by_agent = next(
        (l for l in data["lanes"] if l.get("agent_id") == agent_id or l["id"] == agent_id),
        None,
    )

    if "Stop" not in event:  # ---- SubagentStart ----
        if by_agent:  # 重启/续跑：翻回 running
            by_agent["status"], by_agent["updated"] = "running", now
        else:
            fresh_manual = next(
                (l for l in data["lanes"]
                 if not l.get("agent_id") and l.get("status") == "running"
                 and minutes_since(l.get("updated", "")) <= CLAIM_WINDOW_MIN),
                None,
            )
            if fresh_manual:  # 认领：手动登记行补上 agent_id，不再另立门户
                fresh_manual["agent_id"] = agent_id
                fresh_manual["updated"] = now
            else:  # 无主车道：占位登记，等 Stop 回填描述
                data["lanes"].insert(0, {
                    "id": agent_id, "agent_id": agent_id,
                    "project": os.path.basename(payload.get("cwd") or ""),
                    "title": f"agent {agent_id[:8]}（等待回填）",
                    "model": lane_model(payload.get("agent_type")),
                    "status": "running", "note": "hook 自动登记",
                    "started": now, "updated": now,
                })
    else:  # ---- SubagentStop ----
        desc = next(
            (t.get("description") for t in payload.get("background_tasks") or []
             if t.get("id") == agent_id and t.get("description")),
            "",
        )
        last = (payload.get("last_assistant_message") or "").strip().replace("\n", " ")
        if by_agent is None:
            if not desc:
                return
            by_agent = {"id": agent_id, "agent_id": agent_id,
                        "project": os.path.basename(payload.get("cwd") or ""),
                        "model": lane_model(payload.get("agent_type")),
                        "started": now}
            data["lanes"].insert(0, by_agent)
        if desc and ("等待回填" in by_agent.get("title", "") or by_agent.get("title", "") == agent_id
                     or not by_agent.get("title")):
            by_agent["title"] = desc
        by_agent["status"], by_agent["updated"] = "done", now
        if last:
            by_agent["note"] = last[:80]

    save(data)


try:
    main()
except Exception:
    pass
sys.exit(0)
