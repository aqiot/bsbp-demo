---
name: dto
description: Собрать классы запроса и ответа одного метода получения продуктов клиента.
---

# Классы запроса и ответа

Вход: `examples/spec.md`, если своего `out/spec.md` еще нет. Выход: `out/Products.java`. Один файл.

Перед записью прочитать:

- `memory/semantic/glossary.md`
- `memory/semantic/statuses.md`
- спецификацию, по которой собираешь классы

В файле три класса:

- `ProductsRequest` с полем `clientId`
- `ProductItem` с полями ответа одного продукта
- `ProductsResponse` со списком `items`

Имена полей брать из спецификации и словаря. Коды статусов остаются в семантической памяти. Метод один. После записи запустить `python3 scripts/check.py dto` и остановиться.
