INSERT INTO users (id, name, email, password) VALUES
(1, 'Salma Hassan', 'salma@example.com', '123456'),
(2, 'Nourhan Ali', 'nourhan@example.com', '123456')
ON CONFLICT (id) DO NOTHING;

INSERT INTO products (id, name, category, price, stock) VALUES
(1, 'Velvet Matte Lipstick', 'Lips', 250.0, 15),
(2, 'Silk Glow Foundation', 'Face', 480.0, 10),
(3, 'Volume Lash Mascara', 'Eyes', 220.0, 20),
(4, 'Peach Cream Blush', 'Face', 190.0, 8)
ON CONFLICT (id) DO NOTHING;

INSERT INTO cart_items (id, user_id, product_id, quantity) VALUES
(1, 1, 1, 2),
(2, 1, 3, 1)
ON CONFLICT (id) DO NOTHING;

INSERT INTO orders (id, user_id, total_price, status) VALUES
(1, 1, 720.0, 'completed')
ON CONFLICT (id) DO NOTHING;

INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 2, 250.0),
(2, 1, 3, 1, 220.0)
ON CONFLICT (id) DO NOTHING;

SELECT setval(pg_get_serial_sequence('users', 'id'), COALESCE((SELECT MAX(id) FROM users), 1), true);
SELECT setval(pg_get_serial_sequence('products', 'id'), COALESCE((SELECT MAX(id) FROM products), 1), true);
SELECT setval(pg_get_serial_sequence('cart_items', 'id'), COALESCE((SELECT MAX(id) FROM cart_items), 1), true);
SELECT setval(pg_get_serial_sequence('orders', 'id'), COALESCE((SELECT MAX(id) FROM orders), 1), true);
SELECT setval(pg_get_serial_sequence('order_items', 'id'), COALESCE((SELECT MAX(id) FROM order_items), 1), true);