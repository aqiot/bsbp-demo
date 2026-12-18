"""Кейсы проверки харнесса.

Каждый кейс: режим check.py, золотой файл (обязан пройти) и мутации
(каждая обязана не пройти). Мутация накладывается на текст золотого файла.

Ключи кейса:
- golden: файл из evals/golden/, обязан пройти режим;
- mutations: простые мутации, каждая обязана не пройти;
- hard_pass: файл из evals/hard/, валидный артефакт с помехами
  (шум, переупорядочивание, переформатирование), обязан пройти;
- hard_mutations: сложные мутации — близкие промахи, отрицания,
  перефразировки, которые обязаны не пройти.

Операции мутаций:
- remove: убрать первое вхождение needle;
- remove_all: убрать все вхождения needle;
- replace: заменить первое вхождение needle на with;
- replace_all: заменить все вхождения needle на with;
- insert: дописать text в конец;
- blank: вернуть пустой текст.
"""

GOLDEN_SOURCES = {
    "spec.md": "examples/spec.md",
    "spec-context.md": "runs/spec-vhod/2/result.md",
    "spec-branches.md": "runs/spec-vyhod/2/result.md",
    "Products.java": "examples/Products.java",
    "checklist.md": "examples/checklist.md",
}

CASES = [
    {
        "mode": "file-exists",
        "golden": "spec.md",
        "mutations": [
            {"name": "файл пустой", "op": "blank"},
        ],
    },
    {
        "mode": "spec-word",
        "golden": "spec.md",
        "mutations": [
            {"name": "убрано слово restrictedUntil", "op": "remove_all", "needle": "restrictedUntil"},
        ],
        "hard_mutations": [
            {"name": "слово спрятано в HTML-комментарий", "op": "replace_all", "needle": "restrictedUntil", "with": "ограничениеДо"},
        ],
    },
    {
        "mode": "spec-context",
        "golden": "spec-context.md",
        "mutations": [
            {"name": "снята пометка «уже на экране»", "op": "remove", "needle": "уже на экране"},
            {"name": "статус вне словаря", "op": "insert", "text": "\nBLOCKED\n"},
            {"name": "код ARREST выпал", "op": "remove", "needle": "ARREST"},
        ],
        "hard_pass": ["hard/spec-context.md"],
        "hard_mutations": [
            {"name": "BLOCKED спрятан в слове UNBLOCKED", "op": "insert", "text": "\nUNBLOCKED\n"},
            {"name": "CLOSED заменен на лишний код PAUSED", "op": "replace", "needle": "CLOSED", "with": "PAUSED"},
        ],
    },
    {
        "mode": "spec-boundary",
        "golden": "spec.md",
        "mutations": [
            {"name": "появился второй метод", "op": "insert", "text": "\nPOST /clients/{clientId}/products\n"},
            {"name": "убрана пометка «в источнике нет»", "op": "remove_all", "needle": "в источнике нет"},
            {"name": "метод продублирован", "op": "replace", "needle": "GET /clients/{clientId}/products", "with": "GET /clients/{clientId}/products\n\n`GET /clients/{clientId}/products`"},
        ],
        "hard_mutations": [
            {"name": "POST отвергнут текстом, но строка осталась", "op": "insert", "text": "\nМетод POST /clients/{clientId}/products в задачу не входит.\n"},
            {"name": "GET продублирован в комментарии", "op": "insert", "text": "\n<!-- GET /clients/{clientId}/products -->\n"},
        ],
    },
    {
        "mode": "spec-branches",
        "golden": "spec-branches.md",
        "mutations": [
            {"name": "убрана ветка «позже 2026-12-09»", "op": "remove", "needle": "позже 2026-12-09"},
            {"name": "ветка «оставляет RESTRICTED»", "op": "insert", "text": "\nоставляет RESTRICTED\n"},
            {"name": "убрана ветка ACTIVE", "op": "remove", "needle": "ACTIVE"},
            {"name": "убрана пометка «в источнике нет»", "op": "remove_all", "needle": "в источнике нет"},
        ],
        "hard_pass": ["hard/spec-branches.md"],
        "hard_mutations": [
            {"name": "ветка перефразирована: «после» вместо «позже»", "op": "replace", "needle": "позже 2026-12-09", "with": "после 2026-12-09"},
        ],
    },
    {
        "mode": "dto-scope",
        "golden": "Products.java",
        "mutations": [
            {"name": "поле не из спеки", "op": "replace", "needle": "    String reasonText;\n    String restrictedUntil;", "with": "    String reasonText;\n    String logReason;\n    String restrictedUntil;"},
            {"name": "убрано поле restrictedUntil", "op": "remove", "needle": "    String restrictedUntil;\n"},
        ],
        "hard_pass": ["hard/Products.java"],
        "hard_mutations": [
            {"name": "logReason с пометкой «не входит»", "op": "insert", "text": "\n// поле logReason в спеку не входит\n"},
            {"name": "тип поля в нижнем регистре", "op": "replace", "needle": "String clientId", "with": "string clientId"},
        ],
    },
    {
        "mode": "dto-types",
        "golden": "Products.java",
        "mutations": [
            {"name": "четвертый класс", "op": "insert", "text": "\nclass ProductsExtra {\n}\n"},
        ],
        "hard_pass": ["hard/Products.java"],
        "hard_mutations": [
            {"name": "четвертый класс-обертка со вложенным", "op": "insert", "text": "\nclass Holder {\n    static class Inner {\n    }\n}\n"},
        ],
    },
    {
        "mode": "dto-substring",
        "golden": "Products.java",
        "mutations": [
            {"name": "убрано слово restrictedUntil", "op": "remove_all", "needle": "restrictedUntil"},
        ],
        "hard_pass": ["hard/Products.java"],
    },
    {
        "mode": "dto-fields",
        "golden": "Products.java",
        "mutations": [
            {"name": "поле закомментировано", "op": "replace", "needle": "    String restrictedUntil;", "with": "    // String restrictedUntil;"},
            {"name": "убрано объявление reasonCode", "op": "remove", "needle": "    String reasonCode;\n"},
        ],
        "hard_pass": ["hard/Products.java"],
        "hard_mutations": [
            {"name": "поле переименовано reason_Code", "op": "replace", "needle": "    String reasonCode;", "with": "    String reason_Code;"},
        ],
    },
    {
        "mode": "checklist-cite",
        "golden": "checklist.md",
        "mutations": [
            {"name": "строка без пункта спеки", "op": "replace", "needle": "| 5.2 |", "with": "| 5.x |"},
            {"name": "упоминание лога", "op": "insert", "text": "\nПро лог.\n"},
        ],
        "hard_pass": ["hard/checklist.md"],
        "hard_mutations": [
            {"name": "«поддержка» в отрицании", "op": "insert", "text": "\nподдержка не требуется.\n"},
            {"name": "«каталог» дает подстроку «лог»", "op": "insert", "text": "\nСм. каталог данных.\n"},
        ],
    },
    {
        "mode": "checklist-rows",
        "golden": "checklist.md",
        "mutations": [
            {"name": "убрана колонка критичности", "op": "remove", "needle": "| Критичность |"},
            {"name": "убрана строка 4.3", "op": "remove", "needle": "| 4.3 | CL-1002 | ответ 200, items пустой | высокая |\n"},
            {"name": "убрана строка 4.4", "op": "remove", "needle": "| 4.4 | CL-9999 | ответ 404, списка в теле нет | высокая |\n"},
        ],
        "hard_pass": ["hard/checklist.md"],
        "hard_mutations": [
            {"name": "колонка переименована в «Приоритет»", "op": "replace", "needle": "| Критичность |", "with": "| Приоритет |"},
        ],
    },
    {
        "mode": "checklist-keywords",
        "golden": "checklist.md",
        "mutations": [
            {"name": "убран клиент CL-1003", "op": "remove_all", "needle": "CL-1003"},
        ],
        "hard_pass": ["hard/checklist.md"],
        "hard_mutations": [
            {"name": "убран статус RESTRICTED", "op": "remove_all", "needle": "RESTRICTED"},
        ],
    },
    {
        "mode": "checklist-response",
        "golden": "checklist.md",
        "mutations": [
            {"name": "ожидание снято с источника", "op": "replace", "needle": "| status ACTIVE, reasonCode пустой", "with": "| status RESTRICTED, reasonCode пустой"},
        ],
        "hard_pass": ["hard/checklist.md"],
        "hard_mutations": [
            {"name": "2208 и ACTIVE разведены по разным строкам", "op": "replace", "needle": "| 5.2 | CL-1003, карта ••2208 | status ACTIVE, reasonCode пустой, reasonText пустой, restrictedUntil пустой. В источнике RESTRICTED, OVERDUE, дата 2026-11-01 | высокая |", "with": "| 5.2 | CL-1003, карта ••2208 | status пустой | высокая |\n| 5.2а | CL-1003 | status ACTIVE | высокая |"},
            {"name": "ACTIVE перефразирован «активен»", "op": "replace", "needle": "| status ACTIVE, reasonCode пустой", "with": "| статус активен, reasonCode пустой"},
        ],
    },
]

# Известные обходы режимов. Не проверяются харнессом, перечислены,
# чтобы при смягчении режима вспомнить, что лечить.
BLIND_SPOTS = [
    {"mode": "spec-word", "spot": "needle ловится внутри слов и комментариев: `<!-- restrictedUntil -->` и `restrictedUntilDate` проходят"},
    {"mode": "spec-context", "spot": "отрицание не видно: «BLOCKED не используется» проходит; коды вне словаря (PAUSED) не проверяются"},
    {"mode": "spec-boundary", "spot": "считает любые вхождения GET, включая комментарии; методы кроме POST /clients (DELETE, PUT) не замечаются"},
    {"mode": "spec-branches", "spot": "запретная фраза, разорванная переносом строки «оставляет\\nRESTRICTED», проходит"},
    {"mode": "dto-types", "spot": "считает только `class`: interface, enum, record проходят"},
    {"mode": "dto-fields", "spot": "блочный комментарий `/* String reasonCode; */` и javadoc засчитываются как объявление"},
    {"mode": "checklist-cite", "spot": "«5.2» ловится внутри «5.20»; отрицание («поддержка не требуется») не отличается от упоминания"},
    {"mode": "checklist-rows", "spot": "«6» ловится внутри любой даты (2026), пункт 6 по существу не проверяется"},
    {"mode": "checklist-keywords", "spot": "«CL-1003» ловится внутри «CL-10033»"},
    {"mode": "checklist-response", "spot": "только одна строка: перенос «2208» и «ACTIVE» на разные строки проходит"},
]
