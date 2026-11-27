from fastapi import APIRouter
from core.exceptions import BadRequestError, NotFoundError
from data import users, products, cart_items, orders, order_items

router = APIRouter(prefix="/orders", tags=["Orders"])


def _next_id(items):
    if not items:
        return 1
    return max(item["id"] for item in items) + 1


def _find_user(user_id):
    for user in users:
        if user["id"] == user_id:
            return user
    return None


def _find_product(product_id):
    for product in products:
        if product["id"] == product_id:
            return product
    return None


@router.post("/checkout/{user_id}")
def checkout(user_id: int):
    if not _find_user(user_id):
        raise NotFoundError("User not found")

    user_cart = [item for item in cart_items if item["user_id"] == user_id]
    if not user_cart:
        raise BadRequestError("Cart is empty")

    prepared = []
    total_price = 0.0

    for item in user_cart:
        product = _find_product(item["product_id"])
        if not product:
            raise NotFoundError(f"Product {item['product_id']} not found")
        if item["quantity"] > product["stock"]:
            raise BadRequestError(f"Not enough stock for {product['name']}")

        total_price += product["price"] * item["quantity"]
        prepared.append({
            "product": product,
            "quantity": item["quantity"],
            "unit_price": product["price"],
        })

    for line in prepared:
        line["product"]["stock"] -= line["quantity"]

    order_id = _next_id(orders)
    new_order = {
        "id": order_id,
        "user_id": user_id,
        "total_price": total_price,
        "status": "completed",
    }
    orders.append(new_order)

    created_items = []
    for line in prepared:
        new_order_item = {
            "id": _next_id(order_items),
            "order_id": order_id,
            "product_id": line["product"]["id"],
            "quantity": line["quantity"],
            "unit_price": line["unit_price"],
        }
        order_items.append(new_order_item)
        created_items.append(new_order_item)

    cart_items[:] = [item for item in cart_items if item["user_id"] != user_id]

    return {
        "order": new_order,
        "items": created_items,
    }


@router.get("/user/{user_id}")
def get_user_orders(user_id: int):
    if not _find_user(user_id):
        raise NotFoundError("User not found")

    products_map = {p["id"]: p for p in products}
    user_orders_list = []

    for order in orders:
        if order["user_id"] == user_id:
            items_for_order = []
            for oi in order_items:
                if oi["order_id"] == order["id"]:
                    prod = products_map.get(oi["product_id"], {})
                    items_for_order.append({
                        "product_id": oi["product_id"],
                        "product_name": prod.get("name", ""),
                        "quantity": oi["quantity"],
                        "unit_price": oi["unit_price"],
                    })

            user_orders_list.append({
                "id": order["id"],
                "user_id": order["user_id"],
                "total_price": order["total_price"],
                "status": order["status"],
                "items": items_for_order,
            })

    return user_orders_list