#!/usr/bin/env python3
"""Расход одного прогона Kimi Code: токены, шаги, вызовы инструментов, секунды.

Вход: файл вывода `kimi -p ... --output-format stream-json` или id сессии.
Счетчики лежат в журнале сессии ~/.kimi-code/sessions/*/<id>/agents/main/wire.jsonl.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SESSIONS = Path.home() / ".kimi-code" / "sessions"


def session_id(arg: str) -> str:
    path = Path(arg)
    if not path.exists():
        return arg
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("session_id"):
            return row["session_id"]
    raise SystemExit(f"в {arg} нет session_id")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Команда: python3 scripts/usage.py <stream.jsonl | session_id>", file=sys.stderr)
        return 2
    sid = session_id(argv[1])
    wire = next(SESSIONS.glob(f"*/{sid}/agents/main/wire.jsonl"), None)
    if wire is None:
        raise SystemExit(f"нет журнала сессии {sid}")
    tokens = steps = tools = 0
    ms = 0
    for line in wire.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        kind = row.get("type")
        if kind == "usage.record":
            tokens += sum(v for v in row["usage"].values() if isinstance(v, int))
        elif kind == "context.append_loop_event":
            event = row["event"].get("type")
            steps += event == "step.begin"
            tools += event == "tool.call"
        elif kind == "turn.ended":
            ms += row.get("durationMs") or 0
    print(json.dumps({"session": sid, "tokens": tokens, "steps": steps, "tool_calls": tools, "seconds": round(ms / 1000)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
