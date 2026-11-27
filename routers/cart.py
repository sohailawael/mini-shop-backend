from fastapi import APIRouter
from pydantic import BaseModel
from core.exceptions import BadRequestError, NotFoundError
from data import users, products, cart_items

router = APIRouter(prefix="/cart", tags=["Cart"])


class CartItemCreate(BaseModel):
    user_id: int
    product_id: int
    quantity: int


class CartItemUpdate(BaseModel):
    quantity: int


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


def _find_cart_item(cart_item_id):
    for item in cart_items:
        if item["id"] == cart_item_id:
            return item
    return None


@router.post("/items")
def add_to_cart(payload: CartItemCreate):
    if payload.quantity <= 0:
        raise BadRequestError("Quantity must be greater than 0")
    if not _find_user(payload.user_id):
        raise NotFoundError("User not found")

    product = _find_product(payload.product_id)
    if not product:
        raise NotFoundError("Product not found")

    for item in cart_items:
        if item["user_id"] == payload.user_id and item["product_id"] == payload.product_id:
            new_qty = item["quantity"] + payload.quantity
            if new_qty > product["stock"]:
                raise BadRequestError("Not enough stock available")
            item["quantity"] = new_qty
            return item

    if payload.quantity > product["stock"]:
        raise BadRequestError("Not enough stock available")

    new_item = {
        "id": _next_id(cart_items),
        "user_id": payload.user_id,
        "product_id": payload.product_id,
        "quantity": payload.quantity,
    }
    cart_items.append(new_item)
    return new_item


@router.get("/{user_id}")
def get_cart(user_id: int):
    if not _find_user(user_id):
        raise NotFoundError("User not found")

    items = []
    total_price = 0.0

    for item in cart_items:
        if item["user_id"] == user_id:
            product = _find_product(item["product_id"])
            if product:
                subtotal = product["price"] * item["quantity"]
                total_price += subtotal
                items.append({
                    "id": item["id"],
                    "user_id": item["user_id"],
                    "product_id": item["product_id"],
                    "product_name": product["name"],
                    "unit_price": product["price"],
                    "quantity": item["quantity"],
                    "subtotal": subtotal,
                })

    return {
        "user_id": user_id,
        "items": items,
        "total_price": total_price,
    }


@router.put("/items/{cart_item_id}")
def update_cart_item(cart_item_id: int, payload: CartItemUpdate):
    item = _find_cart_item(cart_item_id)
    if not item:
        raise NotFoundError("Cart item not found")

    if payload.quantity <= 0:
        cart_items.remove(item)
        return {"deleted": True, "id": cart_item_id}

    product = _find_product(item["product_id"])
    if not product:
        raise NotFoundError("Product not found")
    if payload.quantity > product["stock"]:
        raise BadRequestError("Not enough stock available")

    item["quantity"] = payload.quantity
    return item


@router.delete("/items/{cart_item_id}")
def delete_cart_item(cart_item_id: int):
    item = _find_cart_item(cart_item_id)
    if not item:
        raise NotFoundError("Cart item not found")

    cart_items.remove(item)
    return {"deleted": True, "id": cart_item_id}