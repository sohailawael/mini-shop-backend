def get_all_products(
    products_store: list[dict],
    category: str | None = None,
    name: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    skip: int = 0,
    limit: int = 10,
) -> dict:
    result = list(products_store)

    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]

    if name:
        result = [p for p in result if name.lower() in p["name"].lower()]

    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]

    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]

    total = len(result)
    paginated_items = result[skip : skip + limit]

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": paginated_items,
    }


def get_product_by_id(products_store: list[dict], product_id: int) -> dict | None:
    for product in products_store:
        if product["id"] == product_id:
            return product
    return None


def get_low_stock_products(products_store: list[dict], threshold: int = 5) -> list[dict]:
    return [p for p in products_store if p["stock"] < threshold]


def create_product(products_store: list[dict], name: str, category: str, price: float, stock: int) -> dict:
    new_id = max([p["id"] for p in products_store], default=0) + 1
    new_product = {
        "id": new_id,
        "name": name,
        "category": category,
        "price": price,
        "stock": stock,
    }
    products_store.append(new_product)
    return new_product


def update_product(
    products_store: list[dict],
    product_id: int,
    name: str,
    category: str,
    price: float,
    stock: int,
) -> dict | None:
    for product in products_store:
        if product["id"] == product_id:
            product["name"] = name
            product["category"] = category
            product["price"] = price
            product["stock"] = stock
            return product
    return None


def delete_product(products_store: list[dict], product_id: int) -> dict | None:
    for index, product in enumerate(products_store):
        if product["id"] == product_id:
            return products_store.pop(index)
    return None