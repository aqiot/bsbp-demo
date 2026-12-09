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


def resolve(kind: str) -> Path:
    out = ROOT / "out" / FILES[kind]
    example = ROOT / "examples" / FILES[kind]
    if out.exists():
        return out
    return example


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "all"
    try:
        if command == "demo":
            check_demo()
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
            print("Команды: all, demo, spec, dto, checklist", file=sys.stderr)
            return 2
    except (AssertionError, OSError, json.JSONDecodeError) as exc:
        print(f"ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
