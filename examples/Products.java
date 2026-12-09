import java.util.List;

class ProductsRequest {
    String clientId;
}

class ProductItem {
    String productId;
    String name;
    String number;
    String status;
    String reasonCode;
    String reasonText;
    String restrictedUntil;
}

class ProductsResponse {
    List<ProductItem> items;
}
