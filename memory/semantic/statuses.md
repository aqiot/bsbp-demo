# Статусы и причины

Дата стенда: поле `asOf` в `demo-data/clients.json`. На этом стенде это `2026-12-09`. Сравнение идет по календарной дате.

## Статусы

| Код | Текст на карточке |
|---|---|
| ACTIVE | активен |
| RESTRICTED | ограничен |
| CLOSED | закрыт |

## Причины

| Код | Текст на карточке |
|---|---|
| OVERDUE | просрочка |
| ARREST | арест |
| CLIENT_REQUEST | заявление клиента |

## Пересчет в ответе метода

Источник хранит статус до пересчета. В ответе метода статус уже пересчитан.

1. Источник `RESTRICTED`, код `OVERDUE` или `CLIENT_REQUEST`, дата позже `asOf`. В ответе `RESTRICTED`, `reasonCode` и `reasonText` из источника, `restrictedUntil` из источника.
2. Источник `RESTRICTED`, код `OVERDUE` или `CLIENT_REQUEST`, дата раньше `asOf`. В ответе `ACTIVE`, `reasonCode` пустой, `reasonText` пустой, `restrictedUntil` пустой.
3. Источник `RESTRICTED`, код `OVERDUE` или `CLIENT_REQUEST`, даты в источнике нет. В ответе `RESTRICTED`, `reasonCode` и `reasonText` из источника, `restrictedUntil` пустой.
4. Источник `RESTRICTED`, код `ARREST`. Даты в источнике нет. В ответе `RESTRICTED`, `reasonCode` равен `ARREST`, `reasonText` из источника, `restrictedUntil` пустой.
5. Дата равна `asOf`. Ограничение сохраняется, действует пункт 1.
6. Источник `ACTIVE` или `CLOSED`. В ответе тот же статус, `reasonCode` пустой, `reasonText` пустой, `restrictedUntil` пустой.

Время внутри дня в источнике отсутствует. Пометка для спецификации: в источнике нет.

Если в ответе статус `RESTRICTED`, в теле ответа есть `reasonCode` и непустой `reasonText`.
