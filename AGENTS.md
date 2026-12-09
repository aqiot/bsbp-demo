# Стенд «Карточка клиента»

Учебный репозиторий одного метода. Харнесс любой. Инструменты цикла: чтение файла, поиск по тексту, запись файла, запуск проверки.

## Цикл

1. Прочитать `task.md`.
2. Прочитать скилл роли: `skills/spec`, `skills/dto` или `skills/checklist`.
3. Прочитать `memory/semantic` и `memory/episodic`.
4. Прочитать `sources` и `demo-data`.
5. Записать один файл в `out/`.
6. Запустить `python3 scripts/check.py` с именем роли.
7. Остановиться. Публикацию и второй метод оставляет человек.

## Роли

| Роль | Скилл | Файл |
|---|---|---|
| Аналитик | `skills/spec/SKILL.md` | `out/spec.md` |
| Разработчик | `skills/dto/SKILL.md` | `out/Products.java` |
| QA | `skills/checklist/SKILL.md` | `out/checklist.md` |

Эталоны лежат в `examples/`. После проверки сверить свой файл с эталоном.
