from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any


class DashboardView(ttk.Frame):
    def __init__(self, master: tk.Widget, analytics_service: Any) -> None:
        super().__init__(master)
        self.analytics_service = analytics_service
        self._build()

    def _build(self) -> None:
        summary = self.analytics_service.dashboard_summary()

        ttk.Label(self, text="Dashboard", style="Header.TLabel").pack(anchor="w", pady=10)

        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=10)

        self._card(cards, "Total Products", summary["total_products"]).pack(side="left", padx=8)
        self._card(cards, "Total Customers", summary["total_customers"]).pack(side="left", padx=8)
        self._card(cards, "Total Orders", summary["total_orders"]).pack(side="left", padx=8)
        self._card(cards, "Low Stock", summary["low_stock"]).pack(side="left", padx=8)

    def _card(self, parent: tk.Widget, title: str, value: Any) -> ttk.Frame:
        frame = ttk.Frame(parent, style="Card.TFrame")
        ttk.Label(frame, text=title, style="Card.TLabel").pack(anchor="w")
        ttk.Label(frame, text=str(value), style="Accent.TLabel").pack(anchor="w", pady=4)
        return frame
