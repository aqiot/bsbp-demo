#!/usr/bin/env python3
"""Собрать dist/ для выкладки: страница стенда и данные прогонов."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def main() -> int:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "web", DIST / "web")
    (DIST / "runs").mkdir(parents=True)
    for name in ("launch.json", "prompts.json"):
        shutil.copy2(ROOT / "runs" / name, DIST / "runs" / name)
    print("dist/: страница стенда и runs/*.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
