#!/usr/bin/env python3
"""从 DSH 会话记录生成「交接草稿」。

用法：
    python3 handoff.py                    # 当前目录最近一次会话
    python3 handoff.py --session <id>     # 指定会话（id 前缀即可）
    python3 handoff.py --turns 10         # 摘要最近 10 轮
    python3 handoff.py --out /tmp/x.md    # 指定输出

依赖：zstd 命令行（brew install zstd）。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DSH_SESSIONS = Path.home() / ".dsh" / "sessions"
DEFAULT_OUT_DIR = Path.home() / "Learning" / "AgentDev" / "handoff"

# 这些是 harness 注入的「假用户消息」，不是人说的话
SKIP_PREFIXES = (
    "Current runtime context",
    "Time sampled while preparing",
    "Elapsed since",
    "Browser time zone",
    "The approval policy changed",
)


def encode_cwd(cwd: str) -> str:
    return "--" + cwd.strip("/").replace("/", "-") + "--"


def find_session(cwd: str, session_id: str | None) -> Path:
    base = DSH_SESSIONS / encode_cwd(cwd)
    if not base.exists():
        raise SystemExit(f"找不到会话目录：{base}")

    if session_id:
        for d in base.iterdir():
            if d.is_dir() and session_id in d.name:
                return d
        raise SystemExit(f"找不到会话：{session_id}")

    candidates = [
        d for d in base.iterdir() if (d / "session.v4.jsonl.zstd").exists()
    ]
    if not candidates:
        raise SystemExit(f"{base} 下没有会话记录")
    return max(candidates, key=lambda d: (d / "session.v4.jsonl.zstd").stat().st_mtime)


def read_records(session_dir: Path) -> list[dict]:
    path = session_dir / "session.v4.jsonl.zstd"
    proc = subprocess.run(
        ["zstd", "-dc", str(path)],
        capture_output=True,
        text=True,
        errors="ignore",
    )
    if proc.returncode not in (0, 1):  # 1 = 文件还在写入，尾部可能不完整
        raise SystemExit(f"zstd 解压失败：{proc.stderr.strip()}")

    records = []
    for line in proc.stdout.splitlines():
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def is_real_user(rec: dict) -> bool:
    if rec.get("type") != "user/message":
        return False
    data = rec.get("data", {})
    if data.get("source", {}).get("kind") != "user":
        return False
    text = data.get("content", [{}])[0].get("text", "")
    if not text.strip():
        return False
    return not text.startswith(SKIP_PREFIXES)


def user_text(rec: dict) -> str:
    return rec["data"]["content"][0]["text"].strip()


def assistant_text(rec: dict) -> str:
    content = rec.get("data", {}).get("message", {}).get("content", [])
    parts = [c.get("text", "") for c in content if c.get("type") == "text"]
    return "\n".join(p for p in parts if p).strip()


def collect_tools(records: list[dict]) -> tuple[list[str], list[dict]]:
    """返回（工具名统计, 改过的文件列表）。"""
    names: list[str] = []
    files: dict[str, str] = {}
    for rec in records:
        if rec.get("type") != "assistant/message":
            continue
        for c in rec.get("data", {}).get("message", {}).get("content", []):
            if c.get("type") != "tool-call":
                continue
            name = c.get("name", "?")
            names.append(name)
            if name in ("edit", "write"):
                try:
                    args = json.loads(c.get("arguments", "{}"))
                except json.JSONDecodeError:
                    continue
                fp = args.get("file_path")
                if fp:
                    files[fp] = name
    return names, [f"{p}（{n}）" for p, n in files.items()]


def fmt_time(ms: int | float) -> str:
    return datetime.fromtimestamp(ms / 1000).strftime("%m-%d %H:%M")


def truncate(text: str, limit: int = 220) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def render(records: list[dict], session_dir: Path, turns: int) -> str:
    users = [r for r in records if is_real_user(r)]
    assistants = [r for r in records if r.get("type") == "assistant/message"]

    # 每轮最后一条助手文本
    last_by_turn: dict[int, dict] = {}
    for rec in assistants:
        turn = rec.get("data", {}).get("turn")
        if turn is not None and assistant_text(rec):
            last_by_turn[turn] = rec
    turn_ids = sorted(last_by_turn)[-turns:]

    tool_names, changed_files = collect_tools(records)
    title_rec = next((r for r in records if r.get("type") == "session/title"), {})
    title = title_rec.get("data", {}).get("title", "（无标题）")

    times = [r.get("time") for r in records if isinstance(r.get("time"), (int, float))]
    span = f"{fmt_time(min(times))} → {fmt_time(max(times))}" if times else "未知"

    lines = [
        f"# 交接草稿 · {datetime.now():%Y-%m-%d}",
        "",
        f"- 会话：`{session_dir.name}`",
        f"- 标题：{title}",
        f"- 时间范围：{span}",
        f"- 规模：{len(users)} 条用户消息、{len(tool_names)} 次工具调用、"
        f"{len(last_by_turn)} 轮",
        "",
        "## 最近在聊什么",
        "",
    ]
    for i, rec in enumerate(users[-turns:], 1):
        lines.append(f"{i}. {truncate(user_text(rec))}")

    lines += ["", "## 最近的产出", ""]
    for turn in turn_ids:
        rec = last_by_turn[turn]
        lines.append(f"- 第 {turn} 轮：{truncate(assistant_text(rec), 260)}")

    lines += ["", "## 本次改动的文件", ""]
    if changed_files:
        lines += [f"- {f}" for f in changed_files]
    else:
        lines.append("- 无（本会话没有 edit/write）")

    lines += [
        "",
        "## 待补充（手写，2 分钟）",
        "",
        "- [ ] 现在在哪（第几周 / 哪个阶段 / 做到哪）",
        "- [ ] 下一步 3 条",
        "- [ ] 未决问题",
        "- [ ] 关键决策 / 坑",
        "",
        "> 新会话开场白：先读这份文件和 `docs/LEARNINGPLAN.md`，再继续。",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", help="会话 id 或前缀")
    parser.add_argument("--cwd", default=str(Path.cwd()), help="会话对应的工作目录")
    parser.add_argument("--turns", type=int, default=8)
    parser.add_argument("--out", type=Path, help="输出路径")
    args = parser.parse_args()

    session_dir = find_session(args.cwd, args.session)
    records = read_records(session_dir)
    if not records:
        raise SystemExit("会话记录为空")

    text = render(records, session_dir, args.turns)
    out = args.out or (DEFAULT_OUT_DIR / f"handoff-{datetime.now():%Y-%m-%d}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")

    print(f"已写入：{out}")
    print("—" * 40)
    print("\n".join(text.splitlines()[:14]))


if __name__ == "__main__":
    sys.exit(main())
