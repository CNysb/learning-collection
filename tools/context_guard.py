#!/usr/bin/env python3
"""监控 DSH 会话的上下文用量，接近上限时发 macOS 通知。

数据来源：会话记录里最后一条 assistant/message 的 usage.totalTokens。
用法：
    python3 context_guard.py                 # 检查当前目录最近会话
    python3 context_guard.py --limit 1000000 --warn 0.8 --crit 0.9
    python3 context_guard.py --test-notify   # 发一条测试通知
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DSH_SESSIONS = Path.home() / ".dsh" / "sessions"
STATE_FILE = Path.home() / "Learning" / "AgentDev" / "handoff" / ".contextguard-state.json"
LOG_FILE = Path.home() / "Learning" / "AgentDev" / "handoff" / "context-alert.log"
CREDENTIALS = Path.home() / ".dsh" / ".credentials.yaml"
ZSTD = shutil.which("zstd") or "/opt/homebrew/bin/zstd"
MIN_SESSION_BYTES = 64 * 1024  # 忽略刚创建/一次性的小会话
CST = timezone(timedelta(hours=8))
PEAK_HOURS = set(range(9, 12)) | set(range(14, 18))
RATES = {  # 元 / 百万 tokens，deepseek-flash
    True: {"hit": 0.04, "in": 2.0, "out": 8.0},   # 高峰
    False: {"hit": 0.02, "in": 1.0, "out": 4.0},  # 空闲
}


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
    candidates = [d for d in base.iterdir() if (d / "session.v4.jsonl.zstd").exists()]
    if not candidates:
        raise SystemExit(f"{base} 下没有会话记录")
    return max(candidates, key=lambda d: (d / "session.v4.jsonl.zstd").stat().st_mtime)


def find_any_session() -> Path:
    """跨所有工作目录，找最近修改过且不是一次性的会话。"""
    best: tuple[float, Path] | None = None
    for cwd_dir in DSH_SESSIONS.iterdir():
        if not cwd_dir.is_dir():
            continue
        for session_dir in cwd_dir.iterdir():
            f = session_dir / "session.v4.jsonl.zstd"
            if not f.exists() or f.stat().st_size < MIN_SESSION_BYTES:
                continue
            mtime = f.stat().st_mtime
            if best is None or mtime > best[0]:
                best = (mtime, session_dir)
    if best is None:
        raise SystemExit("没有找到可监控的会话")
    return best[1]


def latest_usage(session_dir: Path) -> dict | None:
    path = session_dir / "session.v4.jsonl.zstd"
    proc = subprocess.run(
        [ZSTD, "-dc", str(path)],
        capture_output=True,
        text=True,
        errors="ignore",
    )
    if proc.returncode not in (0, 1):
        raise SystemExit(f"zstd 解压失败：{proc.stderr.strip()}")

    usage = None
    for line in proc.stdout.splitlines():
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        u = rec.get("data", {}).get("usage")
        if u and "totalTokens" in u:
            usage = u
    return usage


def notify(title: str, message: str) -> bool:
    script = (
        f'display notification "{message}" '
        f'with title "{title}" sound name "Glass"'
    )
    try:
        subprocess.run(["osascript", "-e", script], check=True, timeout=10)
        return True
    except (subprocess.SubprocessError, OSError):
        return False


def log(line: str) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")


def load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def fetch_balance() -> float | None:
    """查 DeepSeek 余额（CNY）；失败返回 None，不影响上下文监控。"""
    try:
        text = CREDENTIALS.read_text()
    except OSError:
        return None
    m = re.search(r"DEEPSEEK_API_KEY:\s*(sk-[A-Za-z0-9_-]+)", text)
    if not m:
        return None
    req = urllib.request.Request(
        "https://api.deepseek.com/user/balance",
        headers={"Authorization": f"Bearer {m.group(1)}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read())
    except Exception:
        return None
    for info in data.get("balance_infos", []):
        if info.get("currency") == "CNY":
            return float(info.get("total_balance", 0))
    return None


def today_cost() -> float:
    """按官方人民币价格估算今天的模型调用费用。"""
    today = datetime.now(CST).date()
    totals = {
        True: {"hit": 0, "in": 0, "out": 0},
        False: {"hit": 0, "in": 0, "out": 0},
    }
    for f in DSH_SESSIONS.glob("*/session-*/session.v4.jsonl.zstd"):
        try:
            if datetime.fromtimestamp(f.stat().st_mtime, CST).date() != today:
                continue
        except OSError:
            continue
        proc = subprocess.run(
            [ZSTD, "-dc", str(f)], capture_output=True, text=True, errors="ignore"
        )
        for line in proc.stdout.splitlines():
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("type") != "assistant/message":
                continue
            u = rec.get("data", {}).get("usage")
            t = rec.get("time")
            if not u or not t:
                continue
            dt = datetime.fromtimestamp(t / 1000, CST)
            if dt.date() != today:
                continue
            peak = dt.weekday() < 5 and dt.hour in PEAK_HOURS
            b = totals[peak]
            b["hit"] += u.get("cacheReadTokens", 0)
            b["in"] += u.get("inputTokens", 0)
            b["out"] += u.get("outputTokens", 0)

    total = 0.0
    for peak, b in totals.items():
        rate = RATES[peak]
        total += (
            b["hit"] / 1e6 * rate["hit"]
            + b["in"] / 1e6 * rate["in"]
            + b["out"] / 1e6 * rate["out"]
        )
    return total


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cwd", default=str(Path.cwd()))
    parser.add_argument("--session")
    parser.add_argument("--any", action="store_true", help="跨所有工作目录，跟随最近的会话")
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--warn", type=float, default=0.8)
    parser.add_argument("--crit", type=float, default=0.9)
    parser.add_argument("--no-notify", action="store_true")
    parser.add_argument("--no-balance", action="store_true", help="不查余额和今日花费")
    parser.add_argument("--low-balance", type=float, default=10.0, help="余额低于此值时提醒")
    parser.add_argument("--test-notify", action="store_true")
    args = parser.parse_args()

    if args.test_notify:
        ok = notify("DSH 上下文监控", "测试通知：配置成功。")
        print("通知已发送" if ok else "通知发送失败（检查系统通知权限）")
        return

    session_dir = find_any_session() if args.any else find_session(args.cwd, args.session)
    usage = latest_usage(session_dir)
    if not usage:
        raise SystemExit("这条会话里还没有 usage 记录")

    used = usage.get("totalTokens") or (
        usage.get("inputTokens", 0)
        + usage.get("outputTokens", 0)
        + usage.get("cacheReadTokens", 0)
        + usage.get("cacheWriteTokens", 0)
    )
    pct = used / args.limit

    print(f"会话：{session_dir.name}")
    print(f"上下文：{used:,} / {args.limit:,} tokens（{pct:.1%}）")

    balance: float | None = None
    cost: float | None = None
    if not args.no_balance:
        balance = fetch_balance()
        cost = today_cost()
        if balance is not None:
            print(f"余额：{balance:.2f} 元 ｜ 今日：{cost:.2f} 元")
        else:
            print("余额：查询失败（网络或凭据问题）", file=sys.stderr)

    state = load_state()
    today_str = datetime.now(CST).date().isoformat()

    # 余额不足：每天提醒一次
    if (
        balance is not None
        and balance < args.low_balance
        and not args.no_notify
        and state.get("low_balance_on") != today_str
    ):
        if notify(
            "DeepSeek 余额不足",
            f"余额 {balance:.2f} 元，已低于 {args.low_balance:.0f} 元，请及时充值。",
        ):
            state["low_balance_on"] = today_str
            save_state(state)

    level = 0
    if pct >= args.crit:
        level = 2
    elif pct >= args.warn:
        level = 1

    if level == 0:
        state.update({"session": session_dir.name, "level": 0, "used": used})
        save_state(state)
        return

    # 同一会话只在等级上升时提醒一次；换会话重新提醒
    if state.get("session") == session_dir.name and state.get("level", 0) >= level:
        return

    label = "严重" if level == 2 else "警告"
    msg = (
        f"上下文已用 {pct:.0%}（{used/1000:.0f}K / {args.limit/1000:.0f}K）。"
        f"{'建议立刻跑 handoff.py 并开新会话。' if level == 2 else '准备交接：跑 handoff.py。'}"
    )
    if balance is not None:
        msg += f" 余额 {balance:.2f} 元，今日 {cost:.2f} 元。"
    log(f"{label} {pct:.1%} {used} tokens session={session_dir.name}")
    if not args.no_notify and notify(f"DSH 上下文{label}", msg):
        state.update({"session": session_dir.name, "level": level, "used": used})
        save_state(state)
    else:
        print(msg, file=sys.stderr)


if __name__ == "__main__":
    main()
