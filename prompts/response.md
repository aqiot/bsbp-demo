The Job
Собрать ответ метода GET /clients/{clientId}/products для клиентов CL-1001, CL-1002, CL-1003, CL-9999. Записать в out/response.json.

The Why
Проверка сравнивает каждый продукт в ответе с набором примеров, записанным до прогона. Статус из источника без пересчета по дате проверку не проходит.

The Guardrails
Данные брать из demo-data/clients.json, правила из memory/semantic/statuses.md, контракт из sources/method.md. Папку evals/ не открывать. Пустое значение записывать пустой строкой. Формат файла:
{"asOf": "...", "responses": {"CL-1001": {"code": 200, "items": [{"productId": "", "name": "", "number": "", "status": "", "reasonCode": "", "reasonText": "", "restrictedUntil": ""}]}, "CL-9999": {"code": 404}}}

Done well
В файле четыре клиента, у каждого код ответа, статусы пересчитаны на дату стенда. После записи остановиться. Проверку запускает человек.
