#!/usr/bin/env python3
"""Проверка харнесса: золотой набор, мутации и сверка с runs/.

Без аргументов прогоняет всё. Команда --sync-golden переснимает золотые
файлы из репозитория и переписывает golden/manifest.json.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import cases

ROOT = Path(__file__).resolve().parent.parent
EVALS = Path(__file__).resolve().parent
GOLDEN = EVALS / "golden"
MANIFEST = GOLDEN / "manifest.json"

MODULE_PREFIX = {"Спека": "spec", "Классы": "dto", "Чек-лист": "check"}


class EvalError(Exception):
    pass


def load_checker():
    spec = importlib.util.spec_from_file_location("bspb_check", ROOT / "scripts" / "check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mutate(text: str, mutation: dict) -> str:
    op = mutation["op"]
    if op == "blank":
        return ""
    needle = mutation.get("needle")
    if op == "remove":
        if needle not in text:
            raise EvalError(f"мутация «{mutation['name']}»: не нашла {needle!r}")
        return text.replace(needle, "", 1)
    if op == "remove_all":
        if needle not in text:
            raise EvalError(f"мутация «{mutation['name']}»: не нашла {needle!r}")
        return text.replace(needle, "")
    if op == "replace_all":
        if needle not in text:
            raise EvalError(f"мутация «{mutation['name']}»: не нашла {needle!r}")
        return text.replace(needle, mutation["with"])
    if op == "replace":
        if needle not in text:
            raise EvalError(f"мутация «{mutation['name']}»: не нашла {needle!r}")
        return text.replace(needle, mutation["with"], 1)
    if op == "insert":
        return text + mutation["text"]
    raise EvalError(f"мутация «{mutation['name']}»: не знаю операцию {op!r}")


def sync_golden() -> None:
    GOLDEN.mkdir(exist_ok=True)
    manifest = {}
    for name, source in cases.GOLDEN_SOURCES.items():
        src = ROOT / source
        if not src.exists():
            raise EvalError(f"источника нет: {source}")
        dst = GOLDEN / name
        dst.write_bytes(src.read_bytes())
        manifest[name] = {"source": source, "source_sha256": sha256(src), "golden_sha256": sha256(dst)}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"золотой набор переснят: {len(manifest)} файлов")


def verify_golden() -> list[str]:
    errors = []
    if not MANIFEST.exists():
        return [f"нет {MANIFEST.relative_to(ROOT)}: запустите python3 evals/run_evals.py --sync-golden"]
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for name, entry in manifest.items():
        src = ROOT / entry["source"]
        dst = GOLDEN / name
        if not src.exists():
            errors.append(f"золото {name}: источника нет: {entry['source']}")
            continue
        if sha256(src) != entry["source_sha256"]:
            errors.append(f"золото {name}: источник {entry['source']} изменился, запустите --sync-golden")
        if not dst.exists() or sha256(dst) != entry["golden_sha256"]:
            errors.append(f"золото {name}: файл в evals/golden/ не совпадает с манифестом")
    return errors


def expect(checker, mode: str, label: str, text: str, want_ok: bool) -> tuple[int, str | None]:
    ok, message = checker.MODES[mode](text)
    if ok == want_ok:
        return 1, None
    return 0, (
        f"{label}: режим {mode} дал «{'прошла' if ok else 'не прошла'}», "
        f"ожидалось «{'прошла' if want_ok else 'не прошла'}» ({message})"
    )


def run_cases(checker) -> tuple[int, list[str]]:
    ok_count = 0
    errors = []
    for case in cases.CASES:
        mode = case["mode"]
        text = (GOLDEN / case["golden"]).read_text(encoding="utf-8")
        checks = [(f"золото {case['golden']}", text, True)]
        checks += [
            (f"сложный файл {name}", (EVALS / name).read_text(encoding="utf-8"), True)
            for name in case.get("hard_pass", [])
        ]
        for mutation in case["mutations"] + case.get("hard_mutations", []):
            try:
                checks.append((f"{mode} «{mutation['name']}»", mutate(text, mutation), False))
            except EvalError as exc:
                errors.append(str(exc))
        for label, content, want_ok in checks:
            count, error = expect(checker, mode, label, content, want_ok)
            ok_count += count
            if error:
                errors.append(error)
    return ok_count, errors


def drift_runs(checker) -> tuple[int, list[str]]:
    ok_count = 0
    errors = []
    for mode_file in sorted((ROOT / "runs").glob("*/*/mode.txt")):
        run_dir = mode_file.parent
        mode = mode_file.read_text(encoding="utf-8").strip()
        text = (run_dir / "result.md").read_text(encoding="utf-8")
        actual, _ = checker.MODES[mode](text)
        recorded = (run_dir / "check.txt").read_text(encoding="utf-8").startswith("Прошла.")
        if actual == recorded:
            ok_count += 1
        else:
            errors.append(
                f"{run_dir.relative_to(ROOT)}: режим {mode} дал "
                f"{'прошла' if actual else 'не прошла'}, в check.txt записано "
                f"{'прошла' if recorded else 'не прошла'}"
            )
    return ok_count, errors


def drift_launch() -> tuple[int, list[str]]:
    ok_count = 0
    errors = []
    launch = json.loads((ROOT / "runs" / "launch.json").read_text(encoding="utf-8"))
    for module in launch["modules"]:
        prefix = MODULE_PREFIX[module["name"]]
        for index, run in enumerate(module["runs"]):
            check_file = ROOT / "runs" / f"{prefix}-vhod" / str(index + 1) / "check.txt"
            recorded = check_file.read_text(encoding="utf-8").startswith("Прошла.")
            if run["ok"] == recorded:
                ok_count += 1
            else:
                errors.append(
                    f"launch.json {module['name']} прогон {index + 1}: ok={run['ok']}, "
                    f"а {check_file.relative_to(ROOT)} записано {'прошла' if recorded else 'не прошла'}"
                )
    return ok_count, errors


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("Команда: python3 evals/run_evals.py [--sync-golden]", file=sys.stderr)
        return 2
    if len(argv) == 2:
        if argv[1] == "--sync-golden":
            try:
                sync_golden()
            except EvalError as exc:
                print(f"ошибка: {exc}", file=sys.stderr)
                return 1
            return 0
        print("Команда: python3 evals/run_evals.py [--sync-golden]", file=sys.stderr)
        return 2

    checker = load_checker()
    errors = verify_golden()
    ok_count = 0
    if not errors:
        for count, found in (run_cases(checker), drift_runs(checker), drift_launch()):
            ok_count += count
            errors.extend(found)
    for error in errors:
        print(f"ошибка: {error}", file=sys.stderr)
    total = ok_count + len(errors)
    print(f"итог: {ok_count} из {total} проверок прошло")
    if not errors:
        print("слепые зоны режимов (известные обходы, в счёт не идут):")
        for spot in cases.BLIND_SPOTS:
            print(f"  - {spot['mode']}: {spot['spot']}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
