from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from app.config import DATE_FORMAT
from app.database.connection import get_connection


class AnalyticsService:
    def _since_date(self, range_days: int | None) -> str | None:
        if not range_days:
            return None
        return (datetime.now() - timedelta(days=range_days)).strftime(DATE_FORMAT)

    def top_products(self, range_days: int | None = None) -> list[dict[str, Any]]:
        since_date = self._since_date(range_days)
        query = (
            """
            SELECT p.id, p.sku, p.name, SUM(oi.quantity) AS units_sold
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            JOIN products p ON oi.product_id = p.id
            """
        )
        params: list[str] = []
        if since_date:
            query += " WHERE o.order_date >= ?"
            params.append(since_date)
        query += " GROUP BY p.id, p.sku, p.name ORDER BY units_sold DESC LIMIT 5"

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def top_customers(self, range_days: int | None = None) -> list[dict[str, Any]]:
        since_date = self._since_date(range_days)
        query = (
            """
            SELECT c.id, c.full_name, SUM(o.total_amount) AS total_spend
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            """
        )
        params: list[str] = []
        if since_date:
            query += " WHERE o.order_date >= ?"
            params.append(since_date)
        query += " GROUP BY c.id, c.full_name ORDER BY total_spend DESC LIMIT 5"

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def purchase_frequency(self) -> list[dict[str, Any]]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT c.id, c.full_name, o.order_date
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                ORDER BY c.id, o.order_date ASC
                """,
            )
            rows = cur.fetchall()

        result: dict[int, dict[str, Any]] = {}
        for row in rows:
            cid = row["id"]
            if cid not in result:
                result[cid] = {"customer_id": cid, "customer_name": row["full_name"], "dates": []}
            result[cid]["dates"].append(datetime.strptime(row["order_date"], DATE_FORMAT))

        output = []
        for cid, info in result.items():
            dates = info["dates"]
            order_count = len(dates)
            avg_days = None
            if order_count >= 2:
                deltas = [(dates[i] - dates[i - 1]).days for i in range(1, order_count)]
                avg_days = sum(deltas) / len(deltas) if deltas else None
            output.append(
                {
                    "customer_id": cid,
                    "customer_name": info["customer_name"],
                    "order_count": order_count,
                    "avg_days_between": avg_days,
                }
            )
        return output

    def customer_segmentation(self) -> list[dict[str, Any]]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT c.id, c.full_name, COALESCE(SUM(o.total_amount), 0) AS total_spend
                FROM customers c
                LEFT JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id, c.full_name
                ORDER BY total_spend DESC
                """,
            )
            rows = [dict(row) for row in cur.fetchall()]

        total_customers = len(rows)
        if total_customers == 0:
            return []

        seg_a_count = max(1, int(total_customers * 0.2))
        seg_b_count = max(1, int(total_customers * 0.3))

        output = []
        for idx, row in enumerate(rows):
            if idx < seg_a_count:
                segment = "A"
            elif idx < seg_a_count + seg_b_count:
                segment = "B"
            else:
                segment = "C"
            output.append(
                {
                    "customer_id": row["id"],
                    "customer_name": row["full_name"],
                    "total_spend": row["total_spend"],
                    "segment": segment,
                }
            )
        return output

    def dashboard_summary(self) -> dict[str, int]:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) AS count FROM products")
            total_products = cur.fetchone()["count"]
            cur.execute("SELECT COUNT(*) AS count FROM customers")
            total_customers = cur.fetchone()["count"]
            cur.execute("SELECT COUNT(*) AS count FROM orders")
            total_orders = cur.fetchone()["count"]
            cur.execute("SELECT COUNT(*) AS count FROM products WHERE quantity <= reorder_level")
            low_stock = cur.fetchone()["count"]

        return {
            "total_products": total_products,
            "total_customers": total_customers,
            "total_orders": total_orders,
            "low_stock": low_stock,
        }
