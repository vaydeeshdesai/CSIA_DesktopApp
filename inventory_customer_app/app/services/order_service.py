from __future__ import annotations

from datetime import datetime
import sqlite3
from typing import Any

from app.config import DATE_FORMAT, DATETIME_FORMAT
from app.database.connection import get_connection
from app.repositories.order_repo import OrderRepository
from app.services.validation import validate_order_items


class OrderService:
    def __init__(self) -> None:
        self._repo = OrderRepository()

    def create_order(
        self, customer_id: int, items: list[dict[str, Any]], order_date: str | None = None
    ) -> tuple[bool, str]:
        is_valid, errors = validate_order_items(items)
        if not is_valid:
            return False, " ".join(errors)

        order_date = order_date or datetime.now().strftime(DATE_FORMAT)
        created_at = datetime.now().strftime(DATETIME_FORMAT)
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

        try:
            with get_connection() as conn:
                cur = conn.cursor()

                # Check stock and calculate totals
                total_amount = 0.0
                for item in items:
                    cur.execute("SELECT quantity, unit_price FROM products WHERE id = ?", (item["product_id"],))
                    row = cur.fetchone()
                    if not row:
                        return False, "Product not found."
                    if row["quantity"] < item["quantity"]:
                        return False, "Insufficient stock for one or more items."
                    item["unit_price"] = row["unit_price"]
                    item["line_total"] = row["unit_price"] * item["quantity"]
                    total_amount += item["line_total"]

                cur.execute(
                    """
                    INSERT INTO orders (order_number, customer_id, order_date, total_amount, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (order_number, customer_id, order_date, total_amount, created_at),
                )
                order_id = cur.lastrowid

                for item in items:
                    cur.execute(
                        """
                        INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            order_id,
                            item["product_id"],
                            item["quantity"],
                            item["unit_price"],
                            item["line_total"],
                        ),
                    )
                    cur.execute(
                        "UPDATE products SET quantity = quantity - ? WHERE id = ?",
                        (item["quantity"], item["product_id"]),
                    )

            return True, "Order created."
        except sqlite3.IntegrityError as exc:
            return False, f"Order creation failed: {exc}"

    def delete_order(self, order_id: int) -> tuple[bool, str]:
        try:
            with get_connection() as conn:
                cur = conn.cursor()
                cur.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
                items = cur.fetchall()
                if not items:
                    return False, "Order not found."
                for item in items:
                    cur.execute(
                        "UPDATE products SET quantity = quantity + ? WHERE id = ?",
                        (item["quantity"], item["product_id"]),
                    )
                cur.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
                cur.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            return True, "Order deleted."
        except sqlite3.IntegrityError as exc:
            return False, f"Order deletion failed: {exc}"

    def list_orders(self) -> list[dict[str, Any]]:
        return self._repo.list_orders()

    def get_order_details(self, order_id: int) -> dict[str, Any] | None:
        return self._repo.get_order_with_items(order_id)
