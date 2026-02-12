from __future__ import annotations

# pylint: disable=too-many-locals

from datetime import datetime, timedelta
from typing import Any, List

from app.database.connection import get_connection
from app.database.schema import SCHEMA_STATEMENTS
from app.services.security import hash_password


def init_db() -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        for statement in SCHEMA_STATEMENTS:
            cur.execute(statement)

    _seed_if_needed()


def _seed_if_needed() -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) as count FROM products")
        if cur.fetchone()["count"] > 0:
            return

        now = datetime.now()
        created_at = now.strftime("%Y-%m-%d %H:%M:%S")

        # Seed user
        password_hash = hash_password("admin123")
        cur.execute(
            "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
            ("admin@example.com", password_hash, created_at),
        )

        products: list[tuple[str, str, str, float, int, int, str]] = [
            ("SKU-1001", "Wireless Mouse", "Electronics", 25.99, 120, 20, created_at),
            ("SKU-1002", "Mechanical Keyboard", "Electronics", 89.50, 80, 15, created_at),
            ("SKU-1003", "USB-C Cable", "Accessories", 9.99, 200, 50, created_at),
            ("SKU-1004", "Notebook", "Stationery", 3.25, 300, 60, created_at),
            ("SKU-1005", "Desk Lamp", "Home", 29.99, 70, 10, created_at),
            ("SKU-1006", "Water Bottle", "Lifestyle", 14.99, 150, 25, created_at),
            ("SKU-1007", "Backpack", "Accessories", 49.99, 90, 12, created_at),
            ("SKU-1008", "Office Chair", "Home", 179.00, 40, 5, created_at),
        ]
        cur.executemany(
            """
            INSERT INTO products (sku, name, category, unit_price, quantity, reorder_level, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            products,
        )

        customers: list[tuple[str, str, str, str, str, str]] = [
            ("CUST-001", "Alice Carter", "alice@example.com", "555-0101", "12 Oak St", created_at),
            ("CUST-002", "Ben Morales", "ben@example.com", "555-0102", "45 Pine St", created_at),
            ("CUST-003", "Chloe Patel", "chloe@example.com", "555-0103", "89 Maple St", created_at),
            ("CUST-004", "David Kim", "david@example.com", "555-0104", "7 Elm St", created_at),
            ("CUST-005", "Elena Rossi", "elena@example.com", "555-0105", "33 Birch St", created_at),
            ("CUST-006", "Frank Stone", "frank@example.com", "555-0106", "61 Cedar St", created_at),
        ]
        cur.executemany(
            """
            INSERT INTO customers (customer_code, full_name, email, phone, address, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            customers,
        )

        # Seed orders across dates
        cur.execute("SELECT id, unit_price, quantity FROM products")
        product_rows = cur.fetchall()
        product_map: dict[int, dict[str, Any]] = {
            row["id"]: {"price": row["unit_price"], "qty": row["quantity"]} for row in product_rows
        }

        cur.execute("SELECT id FROM customers")
        customer_ids: list[int] = [row["id"] for row in cur.fetchall()]

        orders_to_create = 10
        order_dates: List[str] = []
        for i in range(orders_to_create):
            order_date = (now - timedelta(days=i * 6)).strftime("%Y-%m-%d")
            order_dates.append(order_date)

        for i in range(orders_to_create):
            order_number = f"ORD-{1000 + i}"
            customer_id = customer_ids[i % len(customer_ids)]
            order_date = order_dates[i]
            order_created = (now - timedelta(days=i * 6)).strftime("%Y-%m-%d %H:%M:%S")

            # Choose 2 products per order
            product_ids = list(product_map.keys())
            p1 = product_ids[i % len(product_ids)]
            p2 = product_ids[(i + 3) % len(product_ids)]
            items = [
                (p1, 2 + (i % 3)),
                (p2, 1 + (i % 2)),
            ]

            total_amount = 0.0
            for product_id, qty in items:
                price = product_map[product_id]["price"]
                if product_map[product_id]["qty"] < qty:
                    qty = max(1, product_map[product_id]["qty"])
                line_total = price * qty
                total_amount += line_total

            cur.execute(
                """
                INSERT INTO orders (order_number, customer_id, order_date, total_amount, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (order_number, customer_id, order_date, total_amount, order_created),
            )
            order_id = cur.lastrowid

            for product_id, qty in items:
                price = product_map[product_id]["price"]
                if product_map[product_id]["qty"] < qty:
                    qty = max(1, product_map[product_id]["qty"])
                line_total = price * qty
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (order_id, product_id, qty, price, line_total),
                )
                product_map[product_id]["qty"] -= qty

        # Update product quantities after orders
        for product_id, info in product_map.items():
            cur.execute(
                "UPDATE products SET quantity = ? WHERE id = ?",
                (info["qty"], product_id),
            )
