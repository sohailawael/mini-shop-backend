from copy import deepcopy
from data import (
    cart_items as seed_cart_items,
    order_items as seed_order_items,
    orders as seed_orders,
    products as seed_products,
    users as seed_users,
)
from db.database import get_connection
from models.entities import CartItem, Order, Product, User

_fallback_users = deepcopy(seed_users)
_fallback_products = deepcopy(seed_products)
_fallback_cart_items = deepcopy(seed_cart_items)
_fallback_orders = deepcopy(seed_orders)
_fallback_order_items = deepcopy(seed_order_items)
_fallback_reviews: list[dict] = []
_fallback_inventory_logs: list[dict] = []


def _next_id(items: list[dict]) -> int:
    if not items:
        return 1
    return max(item.get("id", 0) for item in items) + 1


def create_user(user: User) -> int:
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO users (name, email, password)
                        VALUES (%s, %s, %s)
                        RETURNING id
                        """,
                        (user.name, user.email, user.password),
                    )
                    user_id = cur.fetchone()[0]
                conn.commit()
                return user_id
            except Exception:
                conn.rollback()
                raise
    except Exception:
        user_id = _next_id(_fallback_users)
        _fallback_users.append(
            {
                "id": user_id,
                "name": user.name,
                "email": user.email,
                "password": user.password,
            }
        )
        return user_id


def get_user_by_email(email: str):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, email, password FROM users WHERE email = %s",
                    (email,),
                )
                row = cur.fetchone()
                if not row:
                    return None
                return User(id=row[0], name=row[1], email=row[2], password=row[3])
    except Exception:
        for u in _fallback_users:
            if u["email"] == email:
                return User(
                    id=u["id"],
                    name=u["name"],
                    email=u["email"],
                    password=u["password"],
                )
        return None


def get_all_products():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, category, price, stock FROM products ORDER BY id"
                )
                rows = cur.fetchall()
                return [
                    Product(
                        id=r[0],
                        name=r[1],
                        category=r[2],
                        price=float(r[3]),
                        stock=r[4],
                    )
                    for r in rows
                ]
    except Exception:
        return [
            Product(
                id=p["id"],
                name=p["name"],
                category=p["category"],
                price=float(p["price"]),
                stock=p["stock"],
            )
            for p in sorted(_fallback_products, key=lambda x: x["id"])
        ]


def get_product_by_id(product_id: int):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, category, price, stock FROM products WHERE id = %s",
                    (product_id,),
                )
                row = cur.fetchone()
                if not row:
                    return None
                return Product(
                    id=row[0],
                    name=row[1],
                    category=row[2],
                    price=float(row[3]),
                    stock=row[4],
                )
    except Exception:
        for p in _fallback_products:
            if p["id"] == product_id:
                return Product(
                    id=p["id"],
                    name=p["name"],
                    category=p["category"],
                    price=float(p["price"]),
                    stock=p["stock"],
                )
        return None


def create_product(name: str, category: str, price: float, stock: int) -> Product:
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO products (name, category, price, stock)
                        VALUES (%s, %s, %s, %s)
                        RETURNING id, name, category, price, stock
                        """,
                        (name, category, price, stock),
                    )
                    r = cur.fetchone()
                conn.commit()
                return Product(
                    id=r[0],
                    name=r[1],
                    category=r[2],
                    price=float(r[3]),
                    stock=r[4],
                )
            except Exception:
                conn.rollback()
                raise
    except Exception:
        new_id = _next_id(_fallback_products)
        item = {
            "id": new_id,
            "name": name,
            "category": category,
            "price": float(price),
            "stock": stock,
        }
        _fallback_products.append(item)
        return Product(**item)


def update_product_in_db(
    product_id: int, name: str, category: str, price: float, stock: int
) -> Product | None:
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE products
                        SET name = %s, category = %s, price = %s, stock = %s
                        WHERE id = %s
                        RETURNING id, name, category, price, stock
                        """,
                        (name, category, price, stock, product_id),
                    )
                    r = cur.fetchone()
                conn.commit()
                if not r:
                    return None
                return Product(
                    id=r[0],
                    name=r[1],
                    category=r[2],
                    price=float(r[3]),
                    stock=r[4],
                )
            except Exception:
                conn.rollback()
                raise
    except Exception:
        for p in _fallback_products:
            if p["id"] == product_id:
                p["name"] = name
                p["category"] = category
                p["price"] = float(price)
                p["stock"] = stock
                return Product(
                    id=p["id"],
                    name=p["name"],
                    category=p["category"],
                    price=float(p["price"]),
                    stock=p["stock"],
                )
        return None


def delete_product_from_db(product_id: int) -> Product | None:
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        DELETE FROM products
                        WHERE id = %s
                        RETURNING id, name, category, price, stock
                        """,
                        (product_id,),
                    )
                    r = cur.fetchone()
                conn.commit()
                if not r:
                    return None
                return Product(
                    id=r[0],
                    name=r[1],
                    category=r[2],
                    price=float(r[3]),
                    stock=r[4],
                )
            except Exception:
                conn.rollback()
                raise
    except Exception:
        for idx, p in enumerate(_fallback_products):
            if p["id"] == product_id:
                removed = _fallback_products.pop(idx)
                return Product(
                    id=removed["id"],
                    name=removed["name"],
                    category=removed["category"],
                    price=float(removed["price"]),
                    stock=removed["stock"],
                )
        return None


def update_product_stock(product_id: int, change_amount: int, reason: str):
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT stock FROM products WHERE id = %s FOR UPDATE",
                        (product_id,),
                    )
                    row = cur.fetchone()
                    if not row:
                        raise ValueError(f"Product {product_id} not found")
                    new_stock = row[0] + change_amount
                    if new_stock < 0:
                        raise ValueError(f"Insufficient stock for product {product_id}")
                    cur.execute(
                        "UPDATE products SET stock = %s WHERE id = %s",
                        (new_stock, product_id),
                    )
                    cur.execute(
                        """
                        INSERT INTO inventory_logs (product_id, change_amount, reason)
                        VALUES (%s, %s, %s)
                        """,
                        (product_id, change_amount, reason),
                    )
                conn.commit()
                return new_stock
            except Exception:
                conn.rollback()
                raise
    except ValueError:
        raise
    except Exception:
        for p in _fallback_products:
            if p["id"] == product_id:
                new_stock = p["stock"] + change_amount
                if new_stock < 0:
                    raise ValueError(f"Insufficient stock for product {product_id}")
                p["stock"] = new_stock
                _fallback_inventory_logs.append(
                    {
                        "id": _next_id(_fallback_inventory_logs),
                        "product_id": product_id,
                        "change_amount": change_amount,
                        "reason": reason,
                    }
                )
                return new_stock
        raise ValueError(f"Product {product_id} not found")


def get_cart_items_by_user(user_id: int):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, user_id, product_id, quantity
                    FROM cart_items
                    WHERE user_id = %s
                    ORDER BY id
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
                return [
                    CartItem(id=r[0], user_id=r[1], product_id=r[2], quantity=r[3])
                    for r in rows
                ]
    except Exception:
        return [
            CartItem(
                id=c["id"],
                user_id=c["user_id"],
                product_id=c["product_id"],
                quantity=c["quantity"],
            )
            for c in _fallback_cart_items
            if c["user_id"] == user_id
        ]


def create_order_from_cart(user_id: int) -> Order:
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT c.id, c.product_id, c.quantity, p.name, p.price, p.stock
                        FROM cart_items c
                        JOIN products p ON c.product_id = p.id
                        WHERE c.user_id = %s
                        ORDER BY c.id
                        FOR UPDATE OF p
                        """,
                        (user_id,),
                    )
                    items = cur.fetchall()
                    if not items:
                        raise ValueError("Cart is empty")

                    total_price = 0.0
                    order_lines = []

                    for _, product_id, quantity, name, price, stock in items:
                        if stock < quantity:
                            raise ValueError(
                                f"Insufficient stock for {name}: available {stock}, requested {quantity}"
                            )
                        unit_price = float(price)
                        total_price += unit_price * quantity
                        order_lines.append((product_id, quantity, unit_price))

                    cur.execute(
                        """
                        INSERT INTO orders (user_id, total_price, status)
                        VALUES (%s, %s, %s)
                        RETURNING id
                        """,
                        (user_id, total_price, "completed"),
                    )
                    order_id = cur.fetchone()[0]

                    for product_id, quantity, unit_price in order_lines:
                        cur.execute(
                            """
                            INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                            VALUES (%s, %s, %s, %s)
                            """,
                            (order_id, product_id, quantity, unit_price),
                        )
                        cur.execute(
                            """
                            UPDATE products
                            SET stock = stock - %s
                            WHERE id = %s
                            """,
                            (quantity, product_id),
                        )
                        cur.execute(
                            """
                            INSERT INTO inventory_logs (product_id, change_amount, reason)
                            VALUES (%s, %s, %s)
                            """,
                            (product_id, -quantity, f"Order #{order_id} checkout"),
                        )

                    cur.execute(
                        "DELETE FROM cart_items WHERE user_id = %s",
                        (user_id,),
                    )

                conn.commit()
                return Order(
                    id=order_id,
                    user_id=user_id,
                    total_price=total_price,
                    status="completed",
                )
            except Exception:
                conn.rollback()
                raise
    except ValueError:
        raise
    except Exception:
        user_cart = [c for c in _fallback_cart_items if c["user_id"] == user_id]
        if not user_cart:
            raise ValueError("Cart is empty")

        total_price = 0.0
        order_lines = []
        for c in user_cart:
            prod = next((p for p in _fallback_products if p["id"] == c["product_id"]), None)
            if not prod:
                raise ValueError(f"Product {c['product_id']} not found")
            if prod["stock"] < c["quantity"]:
                raise ValueError(
                    f"Insufficient stock for {prod['name']}: available {prod['stock']}, requested {c['quantity']}"
                )
            unit_price = float(prod["price"])
            total_price += unit_price * c["quantity"]
            order_lines.append((prod, c["quantity"], unit_price))

        order_id = _next_id(_fallback_orders)
        for prod, quantity, unit_price in order_lines:
            prod["stock"] -= quantity
            _fallback_order_items.append(
                {
                    "id": _next_id(_fallback_order_items),
                    "order_id": order_id,
                    "product_id": prod["id"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                }
            )
            _fallback_inventory_logs.append(
                {
                    "id": _next_id(_fallback_inventory_logs),
                    "product_id": prod["id"],
                    "change_amount": -quantity,
                    "reason": f"Order #{order_id} checkout",
                }
            )

        _fallback_cart_items[:] = [c for c in _fallback_cart_items if c["user_id"] != user_id]
        _fallback_orders.append(
            {
                "id": order_id,
                "user_id": user_id,
                "total_price": total_price,
                "status": "completed",
            }
        )
        return Order(
            id=order_id,
            user_id=user_id,
            total_price=total_price,
            status="completed",
        )


def cancel_order_and_restore_stock(order_id: int):
    try:
        with get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT status FROM orders WHERE id = %s FOR UPDATE",
                        (order_id,),
                    )
                    order_row = cur.fetchone()
                    if not order_row:
                        raise ValueError(f"Order {order_id} not found")
                    if order_row[0] == "cancelled":
                        raise ValueError(f"Order {order_id} is already cancelled")

                    cur.execute(
                        """
                        SELECT product_id, quantity
                        FROM order_items
                        WHERE order_id = %s
                        """,
                        (order_id,),
                    )
                    lines = cur.fetchall()

                    for product_id, quantity in lines:
                        cur.execute(
                            "SELECT id FROM products WHERE id = %s FOR UPDATE",
                            (product_id,),
                        )
                        cur.execute(
                            """
                            UPDATE products
                            SET stock = stock + %s
                            WHERE id = %s
                            """,
                            (quantity, product_id),
                        )
                        cur.execute(
                            """
                            INSERT INTO inventory_logs (product_id, change_amount, reason)
                            VALUES (%s, %s, %s)
                            """,
                            (product_id, quantity, f"Order #{order_id} cancelled"),
                        )

                    cur.execute(
                        "UPDATE orders SET status = %s WHERE id = %s",
                        ("cancelled", order_id),
                    )

                conn.commit()
            except Exception:
                conn.rollback()
                raise
    except ValueError:
        raise
    except Exception:
        order = next((o for o in _fallback_orders if o["id"] == order_id), None)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        if order["status"] == "cancelled":
            raise ValueError(f"Order {order_id} is already cancelled")

        lines = [oi for oi in _fallback_order_items if oi["order_id"] == order_id]
        for line in lines:
            prod = next((p for p in _fallback_products if p["id"] == line["product_id"]), None)
            if prod:
                prod["stock"] += line["quantity"]
            _fallback_inventory_logs.append(
                {
                    "id": _next_id(_fallback_inventory_logs),
                    "product_id": line["product_id"],
                    "change_amount": line["quantity"],
                    "reason": f"Order #{order_id} cancelled",
                }
            )
        order["status"] = "cancelled"