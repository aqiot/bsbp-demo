# Стенд «Карточка клиента»

Учебный репозиторий одного метода. Харнесс любой. Инструменты цикла: чтение файла, поиск по тексту, запись файла, запуск проверки.

## Цикл

Промпт один на модуль. Текст в `prompts/`, он совпадает со страницей стенда. Выполнить промпт, который передал человек.

1. Прочитать промпт модуля.
2. Прочитать `task.md` и скилл роли: `skills/spec`, `skills/dto` или `skills/checklist`.
3. Прочитать `memory/semantic` и `memory/episodic`.
4. Прочитать `sources` и `demo-data`.
5. Записать один файл в `out/`.
6. Запустить проверку из таблицы.
7. Остановиться. Публикацию и второй метод оставляет человек.

| Модуль | Промпт | Файл | Проверка |
|---|---|---|---|
| Спека | `prompts/spec.md` | `out/spec.md` | `python3 scripts/check.py spec` |
| Классы | `prompts/classes.md` | `out/Products.java` | `python3 scripts/check.py dto` |
| Чек-лист | `prompts/checklist.md` | `out/checklist.md` | `python3 scripts/check.py checklist` |
| Ответ метода | `prompts/response.md` | `out/response.json` | запускает человек: `python3 scripts/check.py eval` |

Папку `evals/` автор не открывает: там набор примеров и ожидаемый ответ. Ее читают проверка и судья.

## Роли

| Роль | Скилл | Файл |
|---|---|---|
| Аналитик | `skills/spec/SKILL.md` | `out/spec.md` |
| Разработчик | `skills/dto/SKILL.md` | `out/Products.java` |
| QA | `skills/checklist/SKILL.md` | `out/checklist.md` |

Эталоны лежат в `examples/`. После проверки сверить свой файл с эталоном.

Показ цикла на странице `web/`: каталог `runs/`, у каждого шага прогон 1 и прогон 2. Снимок для живого повтора ставится командой `python3 scripts/use.py <шаг> <прогон>` в папку `work/`.
