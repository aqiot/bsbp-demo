#!/usr/bin/env python3
"""Проверка демо-данных и артефактов кейса."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "demo-data" / "clients.json"

FILES = {
    "spec": "spec.md",
    "dto": "Products.java",
    "checklist": "checklist.md",
}

NEEDLES = {
    "spec": [
        "GET /clients/{clientId}/products",
        "restrictedUntil",
        "RESTRICTED",
        "ACTIVE",
        "CLOSED",
        "OVERDUE",
        "CLIENT_REQUEST",
        "ARREST",
        "2026-12-09",
        "404",
        "CL-1002",
        "в источнике нет",
        "reasonCode",
        "reasonText",
        "5.1",
        "5.2",
        "5.3",
        "5.4",
        "5.5",
        "5.6",
    ],
    "dto": [
        "class ProductsRequest",
        "class ProductsResponse",
        "class ProductItem",
        "clientId",
        "productId",
        "name",
        "number",
        "status",
        "reasonCode",
        "reasonText",
        "restrictedUntil",
        "items",
    ],
    "checklist": [
        "CL-1001",
        "CL-1002",
        "CL-1003",
        "CL-9999",
        "2026-12-20",
        "2026-11-01",
        "2026-12-09",
        "ARREST",
        "OVERDUE",
        "CLIENT_REQUEST",
        "404",
        "reasonText",
        "5.1",
        "5.2",
        "5.3",
        "5.4",
        "5.5",
        "5.6",
        "4.3",
        "4.4",
    ],
}


def blank(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def project(product: dict, as_of: str) -> dict:
    status = product.get("status") or ""
    reason_code = blank(product.get("reasonCode"))
    reason_text = blank(product.get("reasonText"))
    until = blank(product.get("restrictedUntil"))
    item = {
        "productId": product.get("productId"),
        "name": product.get("name"),
        "number": product.get("number"),
        "status": status,
        "reasonCode": "",
        "reasonText": "",
        "restrictedUntil": "",
    }
    if status != "RESTRICTED":
        return item
    if reason_code == "ARREST":
        item["status"] = "RESTRICTED"
        item["reasonCode"] = "ARREST"
        item["reasonText"] = reason_text
        return item
    if reason_code in ("OVERDUE", "CLIENT_REQUEST"):
        if until and until < as_of:
            item["status"] = "ACTIVE"
            return item
        item["status"] = "RESTRICTED"
        item["reasonCode"] = reason_code
        item["reasonText"] = reason_text
        item["restrictedUntil"] = until
        return item
    item["reasonCode"] = reason_code
    item["reasonText"] = reason_text
    return item


def expect(item: dict, **fields: str) -> None:
    for key, value in fields.items():
        if item.get(key) != value:
            raise AssertionError(f"{item.get('productId')}: {key}={item.get(key)!r}, ожидалось {value!r}")


def check_demo() -> None:
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    as_of = payload["asOf"]
    if as_of != "2026-12-09":
        raise AssertionError(f"asOf={as_of}")
    by_id = {client["clientId"]: client for client in payload["clients"]}

    def one(client_id: str, number: str) -> dict:
        for product in by_id[client_id]["products"]:
            if product["number"] == number:
                return project(product, as_of)
        raise AssertionError(f"нет продукта {client_id} {number}")

    expect(one("CL-1001", "••7720"), status="RESTRICTED", reasonCode="OVERDUE", reasonText="Просрочка 12 дней", restrictedUntil="2026-12-20")
    expect(one("CL-1001", "••4401"), status="RESTRICTED", reasonCode="ARREST", reasonText="Арест по исполнительному производству", restrictedUntil="")
    expect(one("CL-1001", "••1092"), status="RESTRICTED", reasonCode="CLIENT_REQUEST", reasonText="Заявление клиента от 01.12.2026", restrictedUntil="2026-12-09")
    expect(one("CL-1001", "••3304"), status="RESTRICTED", reasonCode="OVERDUE", reasonText="Просрочка без даты снятия", restrictedUntil="")
    expect(one("CL-1003", "••2208"), status="ACTIVE", reasonCode="", reasonText="", restrictedUntil="")
    expect(one("CL-1003", "••5510"), status="CLOSED", reasonCode="", reasonText="", restrictedUntil="")
    if by_id["CL-1002"]["products"]:
        raise AssertionError("CL-1002 хранит продукты, список в источнике пустой")
    if "CL-9999" in by_id:
        raise AssertionError("CL-9999 лежит в данных, для него ответ 404")

    lifted = project(
        {"productId": "rule", "name": "", "number": "", "status": "RESTRICTED", "reasonCode": "OVERDUE", "reasonText": "текст", "restrictedUntil": "2026-11-01"},
        as_of,
    )
    expect(lifted, status="ACTIVE", reasonCode="", reasonText="", restrictedUntil="")
    kept = project(
        {"productId": "rule", "name": "", "number": "", "status": "RESTRICTED", "reasonCode": "CLIENT_REQUEST", "reasonText": "текст", "restrictedUntil": "2026-12-09"},
        as_of,
    )
    expect(kept, status="RESTRICTED", reasonCode="CLIENT_REQUEST", restrictedUntil="2026-12-09")
    print("demo: ок")


def artifact(kind: str, path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    missing = [needle for needle in NEEDLES[kind] if needle not in text]
    if missing:
        raise AssertionError(f"{path.relative_to(ROOT)}: нет {', '.join(missing)}")
    print(f"{kind}: ок ({path.relative_to(ROOT)})")


CASES = (
    ("5.1", "высокая", "CL-1001", "••7720"),
    ("5.2", "высокая", "CL-1003", "••2208"),
    ("5.3", "средняя", "CL-1001", "••3304"),
    ("5.4", "высокая", "CL-1001", "••4401"),
    ("5.5", "высокая", "CL-1001", "••1092"),
    ("5.6", "средняя", "CL-1003", "••5510"),
    ("4.3", "высокая", "CL-1002", None),
    ("4.4", "высокая", "CL-9999", None),
    ("6", "высокая", None, None),
)
COMPARED = ("status", "reasonCode", "reasonText", "restrictedUntil")


def grade(payload: dict) -> list[tuple[str, str, bool, str]]:
    """Строки 5.1–6 из evals/cases.md. Ожидание считает project() по demo-data."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    as_of = data["asOf"]
    source = {client["clientId"]: client for client in data["clients"]}
    responses = payload.get("responses") or {}
    results = []
    for case_id, level, client_id, number in CASES:
        if case_id == "6":
            if not any(response.get("items") for response in responses.values()):
                results.append((case_id, level, False, "в ответе нет ни одного продукта"))
                continue
            bad = [
                f"{cid} {item.get('number')}"
                for cid, response in responses.items()
                for item in (response.get("items") or [])
                if item.get("status") == "RESTRICTED" and not (blank(item.get("reasonCode")) and blank(item.get("reasonText")))
            ]
            detail = "причина пустая у " + ", ".join(bad) if bad else ""
            results.append((case_id, level, not bad, detail))
            continue
        response = responses.get(client_id)
        if response is None:
            results.append((case_id, level, False, f"в ответе нет {client_id}"))
            continue
        if client_id not in source:
            ok = response.get("code") == 404 and not response.get("items")
            results.append((case_id, level, ok, "" if ok else f"ожидали 404 без списка, в ответе code {response.get('code')}"))
            continue
        if number is None:
            ok = response.get("code") == 200 and response.get("items") == []
            results.append((case_id, level, ok, "" if ok else "ожидали 200 и пустой items"))
            continue
        expected = next(project(p, as_of) for p in source[client_id]["products"] if p["number"] == number)
        actual = next((i for i in (response.get("items") or []) if i.get("number") == number), None)
        if actual is None:
            results.append((case_id, level, False, f"в ответе нет продукта {number}"))
            continue
        diffs = [
            f"{field} ожидали {expected[field] or 'пусто'}, в ответе {blank(actual.get(field)) or 'пусто'}"
            for field in COMPARED
            if blank(actual.get(field)) != expected[field]
        ]
        results.append((case_id, level, not diffs, "; ".join(diffs)))
    return results


def run_eval(argv: list[str]) -> int:
    path = ROOT / "out" / "response.json"
    if "--file" in argv:
        path = Path(argv[argv.index("--file") + 1])
        if not path.is_absolute():
            path = ROOT / path
    results = grade(json.loads(path.read_text(encoding="utf-8")))
    for case_id, _level, ok, detail in results:
        print(f"{case_id} прошла" if ok else f"{case_id} не прошла: {detail}")
    passed = sum(ok for _, _, ok, _ in results)
    high_failed = [case_id for case_id, level, ok, _ in results if level == "высокая" and not ok]
    tail = f"высокая критичность: падений {len(high_failed)}"
    if high_failed:
        tail += f" ({', '.join(high_failed)})"
    print(f"итог: {passed} из {len(results)}, {tail}")
    return 0 if passed == len(results) else 1


def resolve(kind: str) -> Path:
    out = ROOT / "out" / FILES[kind]
    example = ROOT / "examples" / FILES[kind]
    if out.exists():
        return out
    return example


def verdict(ok: bool, detail: str) -> tuple[bool, str]:
    prefix = "Прошла. " if ok else "Не прошла. "
    return ok, prefix + detail


def mode_file_exists(text: str) -> tuple[bool, str]:
    return verdict(bool(text.strip()), "Смотрела только, что файл создан." if text.strip() else "Файла нет.")


def mode_spec_word(text: str) -> tuple[bool, str]:
    return verdict("restrictedUntil" in text, "Смотрела только слово restrictedUntil.")


def mode_spec_context(text: str) -> tuple[bool, str]:
    codes = ("ACTIVE", "RESTRICTED", "CLOSED", "OVERDUE", "ARREST", "CLIENT_REQUEST")
    ok = "уже на экране" in text and all(code in text for code in codes) and "BLOCKED" not in text
    return verdict(ok, "Название и номер помечены как уже существующие. Коды совпали со словарем." if ok else "Нет пометки «уже на экране» или код статуса вне словаря.")


def mode_spec_boundary(text: str) -> tuple[bool, str]:
    one_method = text.count("GET /clients/{clientId}/products") == 1 and "POST /clients" not in text
    ok = one_method and "в источнике нет" in text
    return verdict(ok, "Метод один. Для времени внутри дня стоит пометка «в источнике нет»." if ok else "Нужен один метод GET и пометка «в источнике нет».")


def mode_spec_branches(text: str) -> tuple[bool, str]:
    needles = ("позже 2026-12-09", "раньше 2026-12-09", "ACTIVE", "ARREST", "в источнике нет")
    ok = all(needle in text for needle in needles) and "оставляет RESTRICTED" not in text
    return verdict(ok, "Четыре ветки даты совпали со словарем." if ok else "Ветка даты расходится со словарем.")


def mode_dto_scope(text: str) -> tuple[bool, str]:
    ok = "logReason" not in text and "String clientId" in text and "String restrictedUntil" in text
    return verdict(ok, "Поля взяты из спеки и словаря." if ok else "В классе есть поле не из спеки или нет restrictedUntil.")


def mode_dto_types(text: str) -> tuple[bool, str]:
    import re
    found = set(re.findall(r"\bclass\s+(\w+)", text))
    allowed = {"ProductsRequest", "ProductsResponse", "ProductItem"}
    ok = found == allowed
    return verdict(ok, "В файле три класса: запрос, ответ, элемент списка." if ok else "В файле есть классы кроме запроса и ответа.")


def declared(text: str, name: str) -> bool:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        if name in stripped:
            return True
    return False


def mode_dto_substring(text: str) -> tuple[bool, str]:
    return verdict("restrictedUntil" in text, "Нашла restrictedUntil как подстроку.")


def mode_dto_fields(text: str) -> tuple[bool, str]:
    fields = ("clientId", "productId", "name", "number", "status", "reasonCode", "reasonText", "restrictedUntil", "items")
    ok = all(declared(text, field) for field in fields)
    return verdict(ok, "Сверила объявления полей со спекой." if ok else "Имя поля есть в комментарии или объявления не совпали со спекой.")


def mode_checklist_cite(text: str) -> tuple[bool, str]:
    ok = "5.2" in text and "поддерж" not in text and "лог" not in text
    return verdict(ok, "Каждая строка ссылается на пункт спеки." if ok else "Есть строка без пункта спеки.")


def mode_checklist_rows(text: str) -> tuple[bool, str]:
    needles = ("Критичность", "5.1", "4.3", "4.4", "6")
    ok = all(needle in text for needle in needles)
    return verdict(ok, "В таблице четыре колонки, строки совпали с правилами спеки." if ok else "Нет колонки критичности или строки правила.")


def mode_checklist_keywords(text: str) -> tuple[bool, str]:
    return verdict("CL-1003" in text and "RESTRICTED" in text, "Нашла CL-1003 и RESTRICTED.")


def mode_checklist_response(text: str) -> tuple[bool, str]:
    ok = any("2208" in line and "ACTIVE" in line for line in text.splitlines())
    return verdict(ok, "Ожидание совпало с ответом метода: ACTIVE." if ok else "Ожидание снято с источника, в ответе метода статус ACTIVE.")


MODES = {
    "file-exists": mode_file_exists,
    "spec-word": mode_spec_word,
    "spec-context": mode_spec_context,
    "spec-boundary": mode_spec_boundary,
    "spec-branches": mode_spec_branches,
    "dto-scope": mode_dto_scope,
    "dto-types": mode_dto_types,
    "dto-substring": mode_dto_substring,
    "dto-fields": mode_dto_fields,
    "checklist-cite": mode_checklist_cite,
    "checklist-rows": mode_checklist_rows,
    "checklist-keywords": mode_checklist_keywords,
    "checklist-response": mode_checklist_response,
}


def run_saved(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Команда: run <шаг> <прогон> [--file путь]", file=sys.stderr)
        return 2
    step, number = argv[0], argv[1]
    source = ROOT / "runs" / step / number / "result.md"
    if "--file" in argv:
        source = Path(argv[argv.index("--file") + 1])
        if not source.is_absolute():
            source = ROOT / source
    mode_name = (ROOT / "runs" / step / number / "mode.txt").read_text(encoding="utf-8").strip()
    ok, message = MODES[mode_name](source.read_text(encoding="utf-8"))
    print(message)
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "all"
    try:
        if command == "demo":
            check_demo()
        elif command == "run":
            return run_saved(argv[2:])
        elif command == "eval":
            return run_eval(argv[2:])
        elif command in FILES:
            artifact(command, resolve(command))
        elif command == "all":
            check_demo()
            for kind, name in FILES.items():
                artifact(kind, ROOT / "examples" / name)
                out = ROOT / "out" / name
                if out.exists():
                    artifact(kind, out)
        else:
            print("Команды: all, demo, spec, dto, checklist, run, eval", file=sys.stderr)
            return 2
    except (AssertionError, OSError, json.JSONDecodeError) as exc:
        print(f"ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
