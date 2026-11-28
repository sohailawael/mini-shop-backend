from data import users, products


def register_user(name: str, email: str, password: str):
    for user in users:
        if user["email"].lower() == email.lower():
            return None

    new_id = max([u["id"] for u in users], default=0) + 1
    new_user = {
        "id": new_id,
        "name": name,
        "email": email,
        "password": password,
    }
    users.append(new_user)
    return new_user


def login_user(email: str, password: str):
    for user in users:
        if user["email"].lower() == email.lower() and user["password"] == password:
            return user
    return None


def get_all_products(category: str | None = None, name: str | None = None):
    result = products

    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]

    if name:
        result = [p for p in result if name.lower() in p["name"].lower()]

    return result


def get_product_by_id(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product
    return None
def get_low_stock_products(threshold: int = 5):
    return [p for p in products if p["stock"] < threshold]


def create_product(name: str, category: str, price: float, stock: int):
    new_id = max([p["id"] for p in products], default=0) + 1
    new_product = {
        "id": new_id,
        "name": name,
        "category": category,
        "price": price,
        "stock": stock,
    }
    products.append(new_product)
    return new_product


def update_product(product_id: int, name: str, category: str, price: float, stock: int):
    for product in products:
        if product["id"] == product_id:
            product["name"] = name
            product["category"] = category
            product["price"] = price
            product["stock"] = stock
            return product
    return None


def delete_product(product_id: int):
    for index, product in enumerate(products):
        if product["id"] == product_id:
            return products.pop(index)
    return None