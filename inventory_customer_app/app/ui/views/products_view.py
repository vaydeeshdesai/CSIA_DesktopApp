from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from app.services.inventory_service import InventoryService
from app.ui.widgets.table import Table
from app.ui.widgets.toast import ToastManager
from app.ui.views.product_form import ProductForm


class ProductsView(ttk.Frame):
    def __init__(self, master: tk.Widget, inventory_service: InventoryService, toast: ToastManager) -> None:
        super().__init__(master)
        self.inventory_service = inventory_service
        self.toast = toast
        self._build()
        self.refresh()

    def _build(self) -> None:
        ttk.Label(self, text="Products", style="Header.TLabel").pack(anchor="w", pady=10)

        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=6)

        ttk.Label(controls, text="Search").pack(side="left")
        self.search_entry = ttk.Entry(controls, width=24)
        self.search_entry.pack(side="left", padx=6)

        ttk.Label(controls, text="Category").pack(side="left", padx=6)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(
            controls, textvariable=self.category_var, width=14, state="readonly"
        )
        self.category_combo.pack(side="left")

        self.low_stock_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            controls, text="Low Stock", variable=self.low_stock_var, command=self.refresh
        ).pack(side="left", padx=6)

        ttk.Label(controls, text="Sort").pack(side="left", padx=6)
        self.sort_var = tk.StringVar(value="Name A-Z")
        self.sort_combo = ttk.Combobox(
            controls,
            textvariable=self.sort_var,
            values=["Name A-Z", "Name Z-A", "Price Asc", "Price Desc", "Quantity"],
            state="readonly",
            width=12,
        )
        self.sort_combo.pack(side="left")

        ttk.Button(controls, text="Apply", command=self.refresh).pack(side="left", padx=6)
        ttk.Button(controls, text="Add", style="Primary.TButton", command=self._add).pack(side="right")
        ttk.Button(controls, text="Edit", command=self._edit).pack(side="right", padx=6)
        ttk.Button(controls, text="Delete", command=self._delete).pack(side="right", padx=6)

        self.table = Table(
            self,
            columns=[
                ("id", "ID", 60),
                ("sku", "SKU", 120),
                ("name", "Name", 180),
                ("category", "Category", 120),
                ("unit_price", "Unit Price", 100),
                ("quantity", "Quantity", 90),
                ("reorder_level", "Reorder", 90),
            ],
        )
        self.table.pack(fill="both", expand=True, pady=8)

    def _load_categories(self) -> None:
        categories = self.inventory_service.list_categories()
        values = ["All"] + categories
        self.category_combo["values"] = values
        if not self.category_var.get():
            self.category_var.set("All")

    def refresh(self) -> None:
        self._load_categories()
        search = self.search_entry.get().strip() or None
        category: str | None = self.category_var.get()
        category = None if category in ("", "All") else category
        low_stock = self.low_stock_var.get()

        sort_key = self.sort_var.get()
        sort_by = None
        sort_dir = "ASC"
        if sort_key == "Name A-Z":
            sort_by = "name"
            sort_dir = "ASC"
        elif sort_key == "Name Z-A":
            sort_by = "name"
            sort_dir = "DESC"
        elif sort_key == "Price Asc":
            sort_by = "unit_price"
            sort_dir = "ASC"
        elif sort_key == "Price Desc":
            sort_by = "unit_price"
            sort_dir = "DESC"
        elif sort_key == "Quantity":
            sort_by = "quantity"
            sort_dir = "DESC"

        products = self.inventory_service.list_products(
            search=search,
            category=category,
            low_stock=low_stock,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
        self.table.set_data(products)

    def _add(self) -> None:
        def submit(data: dict[str, Any]) -> tuple[bool, str]:
            success, message = self.inventory_service.create_product(self._normalize(data))
            self.toast.show(message)
            if success:
                self.refresh()
            return success, message

        ProductForm(self, "Add Product", submit)

    def _edit(self) -> None:
        selected = self.table.get_selected()
        if not selected:
            self.toast.show("Select a product to edit.")
            return

        def submit(data: dict[str, Any]) -> tuple[bool, str]:
            success, message = self.inventory_service.update_product(selected["id"], self._normalize(data))
            self.toast.show(message)
            if success:
                self.refresh()
            return success, message

        ProductForm(self, "Edit Product", submit, product=selected)

    def _delete(self) -> None:
        selected = self.table.get_selected()
        if not selected:
            self.toast.show("Select a product to delete.")
            return
        success, message = self.inventory_service.delete_product(selected["id"])
        self.toast.show(message)
        if success:
            self.refresh()

    def _normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        data["unit_price"] = float(data.get("unit_price", 0) or 0)
        data["quantity"] = int(float(data.get("quantity", 0) or 0))
        data["reorder_level"] = int(float(data.get("reorder_level", 0) or 0))
        return data
