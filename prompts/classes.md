The Job
Собрать классы запроса и ответа для GET /clients/{clientId}/products.

The Why
Проверка читает имена полей в объявлениях. Поле вне спеки и словаря проверку не проходит. Комментарий вместо объявления проверку не проходит.

The Guardrails
Имена полей брать из спеки и словаря. В файле три класса: ProductsRequest, ProductItem, ProductsResponse. Поля объявлены в коде, комментарий полем не считается.

Done well
Есть clientId и restrictedUntil, нет logReason, набор классов равен этим трем, поля объявлены.
