import java.util.List;

/** Запрос: чьи продукты читаем. */
class ProductsRequest {
    /** Идентификатор клиента. */
    String clientId;
}

/** Элемент списка. */
class ProductItem {
    String number;
    String name;
    String productId;
    /** Статус из словаря. */
    String status;
    /** Код причины или пусто. */
    String reasonCode;
    /** Текст причины или пусто. */
    String reasonText;
    /** Дата снятия ограничения или пусто. */
    String restrictedUntil;
}

/** Ответ: список продуктов клиента. */
class ProductsResponse {
    List<ProductItem> items;
}
