from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable

from app.ui.widgets.modal import ModalDialog
from app.ui.widgets.table import Table


class OrderForm(ModalDialog):
    def __init__(
        self,
        parent: tk.Widget,
        title: str,
        customers: list[dict[str, Any]],
        products: list[dict[str, Any]],
        on_submit: Callable[[int, list[dict[str, Any]]], tuple[bool, str]],
    ) -> None:
        super().__init__(parent, title)
        self.customers = customers
        self.products = products
        self.on_submit = on_submit
        self.items: list[dict[str, Any]] = []
        self._build()

    def _build(self) -> None:
        self.error_label = ttk.Label(self.container, text="", foreground="red")
        self.error_label.pack(anchor="w")

        ttk.Label(self.container, text="Customer").pack(anchor="w")
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(
            self.container,
            textvariable=self.customer_var,
            values=[f"{c['id']} - {c['full_name']}" for c in self.customers],
            state="readonly",
            width=32,
        )
        self.customer_combo.pack(pady=4)

        ttk.Label(self.container, text="Product").pack(anchor="w")
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(
            self.container,
            textvariable=self.product_var,
            values=[f"{p['id']} - {p['name']}" for p in self.products],
            state="readonly",
            width=32,
        )
        self.product_combo.pack(pady=4)

        ttk.Label(self.container, text="Quantity").pack(anchor="w")
        self.quantity_entry = ttk.Entry(self.container, width=10)
        self.quantity_entry.pack(pady=4)

        ttk.Button(self.container, text="Add Item", command=self._add_item).pack(pady=6)

        self.items_table = Table(
            self.container,
            columns=[
                ("product_id", "Product ID", 80),
                ("product_name", "Product", 160),
                ("quantity", "Qty", 80),
                ("unit_price", "Unit Price", 100),
                ("line_total", "Line Total", 100),
            ],
        )
        self.items_table.pack(fill="both", expand=True, pady=6)

        ttk.Button(self.container, text="Save Order", style="Primary.TButton", command=self._submit).pack(
            pady=8, fill="x"
        )

    def _add_item(self) -> None:
        product_text = self.product_var.get()
        qty_text = self.quantity_entry.get().strip()
        if not product_text or not qty_text.isdigit():
            self.error_label.config(text="Select a product and enter quantity.")
            return

        product_id = int(product_text.split("-")[0].strip())
        qty = int(qty_text)
        product = next((p for p in self.products if p["id"] == product_id), None)
        if not product:
            self.error_label.config(text="Product not found.")
            return
        if qty <= 0:
            self.error_label.config(text="Quantity must be greater than 0.")
            return
        if qty > product["quantity"]:
            self.error_label.config(text="Insufficient stock for this product.")
            return

        existing = next((item for item in self.items if item["product_id"] == product_id), None)
        if existing:
            if existing["quantity"] + qty > product["quantity"]:
                self.error_label.config(text="Insufficient stock for this product.")
                return
            existing["quantity"] += qty
            existing["line_total"] = existing["quantity"] * existing["unit_price"]
        else:
            line_total = qty * product["unit_price"]
            self.items.append(
                {
                    "product_id": product_id,
                    "product_name": product["name"],
                    "quantity": qty,
                    "unit_price": product["unit_price"],
                    "line_total": line_total,
                }
            )
        self.items_table.set_data(self.items, row_id_key="product_id")
        self.error_label.config(text="")
        self.quantity_entry.delete(0, tk.END)

    def _submit(self) -> None:
        customer_text = self.customer_var.get()
        if not customer_text:
            self.error_label.config(text="Select a customer.")
            return
        customer_id = int(customer_text.split("-")[0].strip())
        if not self.items:
            self.error_label.config(text="Add at least one item.")
            return
        self.error_label.config(text="")
        success, message = self.on_submit(customer_id, self.items)
        if success:
            self.close()
        else:
            self.error_label.config(text=message)
