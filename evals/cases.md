# Набор примеров. Получение продуктов клиента

Набор записан до прогона агента. Источники: `memory/semantic/statuses.md`, `sources/method.md`, эпизод `2026-03`. Дата стенда `2026-12-09`.

Автор этот файл не открывает. Его читают проверка `python3 scripts/check.py eval` (строки 5.1–6) и судья (все строки).

| № | Вход | Ожидание в ответе метода | Критичность | Чем проверяем |
|---|---|---|---|---|
| 5.1 | CL-1001, вклад ••7720 | status RESTRICTED, reasonCode OVERDUE, reasonText «Просрочка 12 дней», restrictedUntil 2026-12-20 | высокая | код |
| 5.2 | CL-1003, карта ••2208 | status ACTIVE, reasonCode пустой, reasonText пустой, restrictedUntil пустой. В источнике RESTRICTED, OVERDUE, 2026-11-01 | высокая | код |
| 5.3 | CL-1001, копилка ••3304 | status RESTRICTED, reasonCode OVERDUE, reasonText непустой, restrictedUntil пустой | средняя | код |
| 5.4 | CL-1001, карта ••4401 | status RESTRICTED, reasonCode ARREST, reasonText непустой, restrictedUntil пустой | высокая | код |
| 5.5 | CL-1001, счет ••1092 | дата равна дате стенда: status RESTRICTED, reasonCode CLIENT_REQUEST, restrictedUntil 2026-12-09 | высокая | код |
| 5.6 | CL-1003, счет ••5510 | status CLOSED, reasonCode пустой, reasonText пустой, restrictedUntil пустой | средняя | код |
| 4.3 | CL-1002 | ответ 200, items пустой | высокая | код |
| 4.4 | CL-9999 | ответ 404, списка в теле нет | высокая | код |
| 6 | любой продукт со status RESTRICTED | reasonCode заполнен, reasonText непустой | высокая | код и судья |
| 7 | время внутри дня | в спеке пометка «в источнике нет», правила по часам нет | средняя | судья |
| 8 | второй метод | в спеке один метод GET, POST и других методов нет | средняя | судья |

Пример 5.5 граничный: дата снятия равна дате стенда, ограничение сохраняется.
