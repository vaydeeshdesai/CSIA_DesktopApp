from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from app.services.analytics_service import AnalyticsService
from app.ui.widgets.table import Table


class AnalyticsView(ttk.Frame):
    def __init__(self, master: tk.Widget, analytics_service: AnalyticsService) -> None:
        super().__init__(master)
        self.analytics_service = analytics_service
        self._build()
        self.refresh()

    def _build(self) -> None:
        ttk.Label(self, text="Analytics", style="Header.TLabel").pack(anchor="w", pady=10)

        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=6)

        ttk.Label(controls, text="Time Range").pack(side="left")
        self.range_var = tk.StringVar(value="All Time")
        self.range_combo = ttk.Combobox(
            controls,
            textvariable=self.range_var,
            values=["Last 7 Days", "Last 30 Days", "Last 90 Days", "All Time"],
            state="readonly",
            width=14,
        )
        self.range_combo.pack(side="left", padx=6)
        ttk.Button(controls, text="Apply", command=self.refresh).pack(side="left")

        self.cards_frame = ttk.Frame(self)
        self.cards_frame.pack(fill="x", pady=10)

        self.top_products_table = Table(
            self,
            columns=[
                ("sku", "SKU", 120),
                ("name", "Product", 180),
                ("units_sold", "Units Sold", 100),
            ],
        )
        self.top_customers_table = Table(
            self,
            columns=[
                ("full_name", "Customer", 180),
                ("total_spend", "Total Spend", 120),
            ],
        )

        ttk.Label(self, text="Top 5 Products", style="Header.TLabel").pack(anchor="w", pady=6)
        self.top_products_table.pack(fill="x", pady=6)

        ttk.Label(self, text="Top 5 Customers", style="Header.TLabel").pack(anchor="w", pady=6)
        self.top_customers_table.pack(fill="x", pady=6)

        ttk.Label(self, text="Purchase Frequency", style="Header.TLabel").pack(anchor="w", pady=6)
        self.frequency_table = Table(
            self,
            columns=[
                ("customer_name", "Customer", 180),
                ("order_count", "Orders", 80),
                ("avg_days_between", "Avg Days Between", 140),
            ],
        )
        self.frequency_table.pack(fill="x", pady=6)

        ttk.Label(self, text="Customer Segmentation", style="Header.TLabel").pack(anchor="w", pady=6)
        self.segment_table = Table(
            self,
            columns=[
                ("customer_name", "Customer", 180),
                ("total_spend", "Total Spend", 120),
                ("segment", "Segment", 80),
            ],
        )
        self.segment_table.pack(fill="x", pady=6)

    def _range_days(self) -> int | None:
        value = self.range_var.get()
        if value == "Last 7 Days":
            return 7
        if value == "Last 30 Days":
            return 30
        if value == "Last 90 Days":
            return 90
        return None

    def refresh(self) -> None:
        range_days = self._range_days()
        top_products = self.analytics_service.top_products(range_days)
        top_customers = self.analytics_service.top_customers(range_days)
        frequency = self.analytics_service.purchase_frequency()
        segments = self.analytics_service.customer_segmentation()

        self.top_products_table.set_data(top_products, row_id_key="id")
        self.top_customers_table.set_data(top_customers, row_id_key="id")
        self.frequency_table.set_data(frequency, row_id_key="customer_id")
        self.segment_table.set_data(segments, row_id_key="customer_id")

        for child in self.cards_frame.winfo_children():
            child.destroy()

        total_customers = len(segments)
        seg_a = len([s for s in segments if s["segment"] == "A"])
        seg_b = len([s for s in segments if s["segment"] == "B"])
        seg_c = len([s for s in segments if s["segment"] == "C"])

        self._card(self.cards_frame, "Customers", total_customers).pack(side="left", padx=8)
        self._card(self.cards_frame, "Segment A", seg_a).pack(side="left", padx=8)
        self._card(self.cards_frame, "Segment B", seg_b).pack(side="left", padx=8)
        self._card(self.cards_frame, "Segment C", seg_c).pack(side="left", padx=8)

    def _card(self, parent: tk.Widget, title: str, value: Any) -> ttk.Frame:
        frame = ttk.Frame(parent, style="Card.TFrame")
        ttk.Label(frame, text=title, style="Card.TLabel").pack(anchor="w")
        ttk.Label(frame, text=str(value), style="Accent.TLabel").pack(anchor="w", pady=4)
        return frame
