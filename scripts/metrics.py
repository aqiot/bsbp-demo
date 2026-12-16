#!/usr/bin/env python3
"""Метрики набора по нескольким прогонам одного промпта.

Вход: папки прогонов. В папке response.json и по желанию usage.json
с полями tokens, steps, seconds.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from check import CASES, grade


def load(run: Path) -> tuple[list[tuple[str, str, bool, str]], dict]:
    results = grade(json.loads((run / "response.json").read_text(encoding="utf-8")))
    usage_path = run / "usage.json"
    usage = json.loads(usage_path.read_text(encoding="utf-8")) if usage_path.exists() else {}
    return results, usage


def main(argv: list[str]) -> int:
    runs = [Path(arg) for arg in argv[1:] if (Path(arg) / "response.json").exists()]
    if not runs:
        print("Команда: python3 scripts/metrics.py evals/runs/response-*", file=sys.stderr)
        return 2
    graded = [(run.name, *load(run)) for run in runs]
    total = len(CASES)

    print("## Прогоны\n")
    print("| Прогон | Пройдено | Падения высокой критичности | Токены | Шаги | Секунды |")
    print("|---|---|---|---|---|---|")
    for name, results, usage in graded:
        passed = sum(ok for _, _, ok, _ in results)
        high = [cid for cid, level, ok, _ in results if level == "высокая" and not ok]
        print(
            f"| {name} | {passed} из {total} | {', '.join(high) or 'нет'} "
            f"| {usage.get('tokens', '–')} | {usage.get('steps', '–')} | {usage.get('seconds', '–')} |"
        )

    n = len(graded)
    print("\n## Примеры\n")
    print("| № | Критичность | Прошел в прогонах | Все прогоны | Хотя бы один |")
    print("|---|---|---|---|---|")
    stable_high = True
    for index, (case_id, level, _, _) in enumerate(CASES):
        count = sum(results[index][2] for _, results, _ in graded)
        if level == "высокая" and count < n:
            stable_high = False
        print(f"| {case_id} | {level} | {count} из {n} | {'да' if count == n else 'нет'} | {'да' if count else 'нет'} |")

    share = sum(ok for _, results, _ in graded for _, _, ok, _ in results) / (n * total)
    tokens = [usage["tokens"] for _, _, usage in graded if "tokens" in usage]
    print("\n## Итог\n")
    print(f"- Доля пройденных примеров по всем прогонам: {share:.0%}.")
    print(f"- Высокая критичность прошла во всех {n} прогонах: {'да' if stable_high else 'нет'}.")
    if tokens:
        print(f"- Токены на прогон в среднем: {sum(tokens) // len(tokens)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
