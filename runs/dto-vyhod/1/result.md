class ProductsRequest { String clientId; }
class ProductItem {
    String productId;
    String name;
    String number;
    String status;
    // restrictedUntil пишется комментарием
}
class ProductsResponse { java.util.List<ProductItem> items; }
