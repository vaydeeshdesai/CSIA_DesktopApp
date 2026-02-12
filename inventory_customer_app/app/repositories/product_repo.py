from __future__ import annotations

from typing import Any

from app.database.connection import get_connection


Row = dict[str, Any]


class ProductRepository:
    def create(self, data: Row) -> int:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO products (sku, name, category, unit_price, quantity, reorder_level, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["sku"],
                    data["name"],
                    data.get("category"),
                    data["unit_price"],
                    data["quantity"],
                    data["reorder_level"],
                    data["created_at"],
                ),
            )
            last_id = cur.lastrowid
            if last_id is None:
                raise RuntimeError("Failed to create product.")
            return int(last_id)

    def update(self, product_id: int, data: Row) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE products
                SET sku = ?, name = ?, category = ?, unit_price = ?, quantity = ?, reorder_level = ?
                WHERE id = ?
                """,
                (
                    data["sku"],
                    data["name"],
                    data.get("category"),
                    data["unit_price"],
                    data["quantity"],
                    data["reorder_level"],
                    product_id,
                ),
            )

    def delete(self, product_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))

    def get(self, product_id: int) -> Row | None:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def list_products(
        self,
        search: str | None = None,
        category: str | None = None,
        low_stock: bool = False,
        sort_by: str | None = None,
        sort_dir: str = "ASC",
    ) -> list[Row]:
        query = "SELECT * FROM products WHERE 1=1"
        params: list[Any] = []
        if search:
            query += " AND (sku LIKE ? OR name LIKE ?)"
            term = f"%{search}%"
            params.extend([term, term])
        if category:
            query += " AND category = ?"
            params.append(category)
        if low_stock:
            query += " AND quantity <= reorder_level"

        if sort_by:
            if sort_by not in {"unit_price", "name", "quantity"}:
                sort_by = "name"
            sort_dir = "DESC" if sort_dir.upper() == "DESC" else "ASC"
            query += f" ORDER BY {sort_by} {sort_dir}"

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def list_categories(self) -> list[str]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != ''")
            return [row["category"] for row in cur.fetchall()]

    def update_quantity(self, product_id: int, quantity: int) -> None:
        with get_connection() as conn:
            conn.execute("UPDATE products SET quantity = ? WHERE id = ?", (quantity, product_id))
