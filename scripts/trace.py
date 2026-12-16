#!/usr/bin/env python3
"""Трасса прогона Kimi Code: шаг, инструмент, аргумент.

Вход: файл вывода `kimi -p ... --output-format stream-json` или id сессии.
"""

from __future__ import annotations

import json
import sys

from usage import SESSIONS, session_id


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Команда: python3 scripts/trace.py <stream.jsonl | session_id>", file=sys.stderr)
        return 2
    sid = session_id(argv[1])
    wire = next(SESSIONS.glob(f"*/{sid}/agents/main/wire.jsonl"), None)
    if wire is None:
        raise SystemExit(f"нет журнала сессии {sid}")
    for line in wire.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        event = row.get("event") or {}
        if row.get("type") != "context.append_loop_event" or event.get("type") != "tool.call":
            continue
        args = event.get("args") or {}
        target = args.get("pattern") or args.get("path") or args.get("command") or ""
        print(f"{event.get('step')}. {event.get('name')} {target}".rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
