from __future__ import annotations

from typing import Any

from app.database.connection import get_connection


Row = dict[str, Any]


class OrderRepository:
    def create_order(self, data: Row) -> int:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO orders (order_number, customer_id, order_date, total_amount, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    data["order_number"],
                    data["customer_id"],
                    data["order_date"],
                    data["total_amount"],
                    data["created_at"],
                ),
            )
            last_id = cur.lastrowid
            if last_id is None:
                raise RuntimeError("Failed to create order.")
            return int(last_id)

    def add_items(self, order_id: int, items: list[Row]) -> None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.executemany(
                """
                INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (
                        order_id,
                        item["product_id"],
                        item["quantity"],
                        item["unit_price"],
                        item["line_total"],
                    )
                    for item in items
                ],
            )

    def list_orders(self) -> list[Row]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT o.*, c.full_name AS customer_name
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                ORDER BY o.order_date DESC
                """,
            )
            return [dict(row) for row in cur.fetchall()]

    def get_order_with_items(self, order_id: int) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT o.*, c.full_name AS customer_name
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                WHERE o.id = ?
                """,
                (order_id,),
            )
            order = cur.fetchone()
            if not order:
                return None
            cur.execute(
                """
                SELECT oi.*, p.name AS product_name, p.sku AS sku
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                WHERE oi.order_id = ?
                """,
                (order_id,),
            )
            items = [dict(row) for row in cur.fetchall()]
            data = dict(order)
            data["items"] = items
            return data

    def delete_order(self, order_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))

    def list_order_items(self, order_id: int) -> list[Row]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT * FROM order_items WHERE order_id = ?
                """,
                (order_id,),
            )
            return [dict(row) for row in cur.fetchall()]
