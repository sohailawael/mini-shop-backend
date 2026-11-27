users = [
    {"id": 1, "name": "Salma Hassan", "email": "salma@example.com", "password": "123456"},
    {"id": 2, "name": "Nourhan Ali", "email": "nourhan@example.com", "password": "123456"},
]

products = [
    {"id": 1, "name": "Velvet Matte Lipstick", "category": "Lips", "price": 250.0, "stock": 15},
    {"id": 2, "name": "Silk Glow Foundation", "category": "Face", "price": 480.0, "stock": 10},
    {"id": 3, "name": "Volume Lash Mascara", "category": "Eyes", "price": 220.0, "stock": 20},
    {"id": 4, "name": "Peach Cream Blush", "category": "Face", "price": 190.0, "stock": 8},
]

cart_items = [
    {"id": 1, "user_id": 1, "product_id": 4, "quantity": 1},
]

orders = [
    {"id": 1, "user_id": 1, "total_price": 720.0, "status": "completed"},
]

order_items = [
    {"id": 1, "order_id": 1, "product_id": 1, "quantity": 2, "unit_price": 250.0},
    {"id": 2, "order_id": 1, "product_id": 3, "quantity": 1, "unit_price": 220.0},
]