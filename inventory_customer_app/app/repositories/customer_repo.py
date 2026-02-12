from __future__ import annotations

from typing import Any

from app.database.connection import get_connection


Row = dict[str, Any]


class CustomerRepository:
    def create(self, data: Row) -> int:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO customers (customer_code, full_name, email, phone, address, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    data["customer_code"],
                    data["full_name"],
                    data.get("email"),
                    data.get("phone"),
                    data.get("address"),
                    data["created_at"],
                ),
            )
            last_id = cur.lastrowid
            if last_id is None:
                raise RuntimeError("Failed to create customer.")
            return int(last_id)

    def update(self, customer_id: int, data: Row) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE customers
                SET customer_code = ?, full_name = ?, email = ?, phone = ?, address = ?
                WHERE id = ?
                """,
                (
                    data["customer_code"],
                    data["full_name"],
                    data.get("email"),
                    data.get("phone"),
                    data.get("address"),
                    customer_id,
                ),
            )

    def delete(self, customer_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM customers WHERE id = ?", (customer_id,))

    def get(self, customer_id: int) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def list_customers(self, sort_by_name: bool = True) -> list[Row]:
        query = "SELECT * FROM customers"
        if sort_by_name:
            query += " ORDER BY full_name ASC"
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]

    def list_recent_purchasers(self, since_date: str) -> list[Row]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT DISTINCT c.*
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                WHERE o.order_date >= ?
                ORDER BY c.full_name ASC
                """,
                (since_date,),
            )
            return [dict(row) for row in cur.fetchall()]
