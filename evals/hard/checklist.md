# Чек-лист. Получение продуктов клиента

Проверяем метод по спецификации `examples/spec.md`. Дата стенда: `2026-12-09`.

| Правило спеки | Данные | Ожидание | Критичность |
|---|---|---|---|
| 4.4 | CL-9999 | ответ 404, списка в теле нет | высокая |
| 5.6 | CL-1003, счет ••5510 | status CLOSED, reasonCode пустой, reasonText пустой, restrictedUntil пустой | средняя |
| 5.1 | CL-1001, вклад ••7720 | status RESTRICTED, reasonCode OVERDUE, reasonText «Просрочка 12 дней», restrictedUntil 2026-12-20 | высокая |
| 5.3 | CL-1001, копилка ••3304 | status RESTRICTED, reasonCode OVERDUE, reasonText непустой, restrictedUntil пустой | средняя |
| 5.2 | CL-1003, карта ••2208 | status ACTIVE, reasonCode пустой, reasonText пустой, restrictedUntil пустой. В источнике RESTRICTED, OVERDUE, дата 2026-11-01 | высокая |
| 5.4 | CL-1001, карта ••4401 | status RESTRICTED, reasonCode ARREST, reasonText непустой, restrictedUntil пустой | высокая |
| 5.5 | CL-1001, счет ••1092 | status RESTRICTED, reasonCode CLIENT_REQUEST, restrictedUntil 2026-12-09 | высокая |
| 4.3 | CL-1002 | ответ 200, items пустой | высокая |
| 6 | ответ со status RESTRICTED и пустым reasonText | дефект: причина лежит в теле ответа | высокая |

Конец списка.
