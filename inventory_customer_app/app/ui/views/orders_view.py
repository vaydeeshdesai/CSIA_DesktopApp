from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from app.services.customer_service import CustomerService
from app.services.inventory_service import InventoryService
from app.services.order_service import OrderService
from app.ui.widgets.table import Table
from app.ui.widgets.toast import ToastManager
from app.ui.views.order_form import OrderForm


class OrdersView(ttk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        order_service: OrderService,
        inventory_service: InventoryService,
        customer_service: CustomerService,
        toast: ToastManager,
    ) -> None:
        super().__init__(master)
        self.order_service = order_service
        self.inventory_service = inventory_service
        self.customer_service = customer_service
        self.toast = toast
        self._build()
        self.refresh()

    def _build(self) -> None:
        ttk.Label(self, text="Orders", style="Header.TLabel").pack(anchor="w", pady=10)

        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=6)
        ttk.Button(controls, text="Add Order", style="Primary.TButton", command=self._add).pack(side="left")
        ttk.Button(controls, text="Delete", command=self._delete).pack(side="left", padx=6)

        self.orders_table = Table(
            self,
            columns=[
                ("id", "ID", 60),
                ("order_number", "Order #", 120),
                ("order_date", "Date", 120),
                ("customer_name", "Customer", 180),
                ("total_amount", "Total", 120),
            ],
            on_select=self._load_details,
        )
        self.orders_table.pack(fill="both", expand=True, pady=8)

        ttk.Label(self, text="Order Details", style="Header.TLabel").pack(anchor="w", pady=6)
        self.items_table = Table(
            self,
            columns=[
                ("product_name", "Product", 180),
                ("sku", "SKU", 120),
                ("quantity", "Qty", 80),
                ("unit_price", "Unit Price", 100),
                ("line_total", "Line Total", 100),
            ],
        )
        self.items_table.pack(fill="both", expand=True)

    def refresh(self) -> None:
        orders = self.order_service.list_orders()
        self.orders_table.set_data(orders)
        self.items_table.set_data([])

    def _add(self) -> None:
        customers = self.customer_service.list_customers()
        products = self.inventory_service.list_products()

        def submit(customer_id: int, items: list[dict[str, Any]]) -> tuple[bool, str]:
            success, message = self.order_service.create_order(customer_id, items)
            self.toast.show(message)
            if success:
                self.refresh()
            return success, message

        OrderForm(self, "Create Order", customers, products, submit)

    def _delete(self) -> None:
        selected = self.orders_table.get_selected()
        if not selected:
            self.toast.show("Select an order to delete.")
            return
        success, message = self.order_service.delete_order(selected["id"])
        self.toast.show(message)
        if success:
            self.refresh()

    def _load_details(self, selected: dict[str, Any]) -> None:
        details = self.order_service.get_order_details(selected["id"])
        items = details.get("items", []) if details else []
        self.items_table.set_data(items, row_id_key="id")
