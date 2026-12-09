#!/usr/bin/env python3
"""Поставить снимок харнесса выбранного прогона в work/."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Команда: python3 scripts/use.py <шаг> <прогон>", file=sys.stderr)
        print("Пример: python3 scripts/use.py spec-vyhod 1", file=sys.stderr)
        return 2
    step, number = argv[1], argv[2]
    src = ROOT / "runs" / step / number / "snapshot"
    if not (src / "SKILL.md").exists():
        print(f"нет снимка {step}/{number}", file=sys.stderr)
        return 1
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(src, WORK / "snapshot")
    mode = (ROOT / "runs" / step / number / "mode.txt").read_text(encoding="utf-8")
    (WORK / "check-mode.txt").write_text(mode, encoding="utf-8")
    (WORK / "step.txt").write_text(f"{step} {number}\n", encoding="utf-8")
    print(f"work/: харнесс {step}, прогон {number}")
    print("Агент читает work/snapshot/SKILL.md и work/snapshot/visible.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
