from typing import Optional


class User:
    def __init__(
        self,
        name: str,
        email: str,
        password: str,
        id: Optional[int] = None,
    ):
        self.id = id
        self.name = name
        self.email = email
        self.password = password


class Product:
    def __init__(
        self,
        name: str,
        category: str,
        price: float,
        stock: int,
        id: Optional[int] = None,
    ):
        self.id = id
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock

    def has_enough_stock(self, quantity: int) -> bool:
        return quantity > 0 and self.stock >= quantity


class CartItem:
    def __init__(
        self,
        user_id: int,
        product_id: int,
        quantity: int,
        id: Optional[int] = None,
    ):
        self.id = id
        self.user_id = user_id
        self.product_id = product_id
        self.quantity = quantity


class Order:
    def __init__(
        self,
        user_id: int,
        total_price: float,
        status: str = "completed",
        id: Optional[int] = None,
    ):
        self.id = id
        self.user_id = user_id
        self.total_price = total_price
        self.status = status


class OrderItem:
    def __init__(
        self,
        order_id: int,
        product_id: int,
        quantity: int,
        unit_price: float,
        id: Optional[int] = None,
    ):
        self.id = id
        self.order_id = order_id
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price


class Review:
    def __init__(
        self,
        user_id: int,
        product_id: int,
        rating: int,
        comment: Optional[str] = None,
        id: Optional[int] = None,
    ):
        self.id = id
        self.user_id = user_id
        self.product_id = product_id
        self.rating = rating
        self.comment = comment


class InventoryLog:
    def __init__(
        self,
        product_id: int,
        change_amount: int,
        reason: str,
        id: Optional[int] = None,
        created_at: Optional[str] = None,
    ):
        self.id = id
        self.product_id = product_id
        self.change_amount = change_amount
        self.reason = reason
        self.created_at = created_at