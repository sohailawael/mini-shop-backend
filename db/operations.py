from db.database import get_connection
from models.entities import CartItem, Order, Product, User


def create_user(user: User) -> int:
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


def get_user_by_email(email: str):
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


def get_all_products():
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


def get_product_by_id(product_id: int):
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


def update_product_stock(product_id: int, change_amount: int, reason: str):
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


def get_cart_items_by_user(user_id: int):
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


def create_order_from_cart(user_id: int) -> Order:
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


def cancel_order_and_restore_stock(order_id: int):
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