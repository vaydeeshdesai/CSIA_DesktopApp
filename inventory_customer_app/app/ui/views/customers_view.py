from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from app.services.customer_service import CustomerService
from app.ui.widgets.table import Table
from app.ui.widgets.toast import ToastManager
from app.ui.views.customer_form import CustomerForm


class CustomersView(ttk.Frame):
    def __init__(self, master: tk.Widget, customer_service: CustomerService, toast: ToastManager) -> None:
        super().__init__(master)
        self.customer_service = customer_service
        self.toast = toast
        self._build()
        self.refresh()

    def _build(self) -> None:
        ttk.Label(self, text="Customers", style="Header.TLabel").pack(anchor="w", pady=10)

        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=6)

        ttk.Label(controls, text="Recent Purchases (days)").pack(side="left")
        self.recent_entry = ttk.Entry(controls, width=6)
        self.recent_entry.pack(side="left", padx=6)
        ttk.Button(controls, text="Filter", command=self.refresh).pack(side="left")
        ttk.Button(controls, text="Clear", command=self._clear_filter).pack(side="left", padx=6)

        ttk.Button(controls, text="Add", style="Primary.TButton", command=self._add).pack(side="right")
        ttk.Button(controls, text="Edit", command=self._edit).pack(side="right", padx=6)
        ttk.Button(controls, text="Delete", command=self._delete).pack(side="right", padx=6)

        self.table = Table(
            self,
            columns=[
                ("id", "ID", 60),
                ("customer_code", "Code", 120),
                ("full_name", "Name", 180),
                ("email", "Email", 180),
                ("phone", "Phone", 120),
            ],
        )
        self.table.pack(fill="both", expand=True, pady=8)

    def refresh(self) -> None:
        recent = self.recent_entry.get().strip()
        days = int(recent) if recent.isdigit() else None
        customers = self.customer_service.list_customers(recent_days=days)
        self.table.set_data(customers)

    def _clear_filter(self) -> None:
        self.recent_entry.delete(0, tk.END)
        self.refresh()

    def _add(self) -> None:
        def submit(data: dict[str, Any]) -> tuple[bool, str]:
            success, message = self.customer_service.create_customer(data)
            self.toast.show(message)
            if success:
                self.refresh()
            return success, message

        CustomerForm(self, "Add Customer", submit)

    def _edit(self) -> None:
        selected = self.table.get_selected()
        if not selected:
            self.toast.show("Select a customer to edit.")
            return

        def submit(data: dict[str, Any]) -> tuple[bool, str]:
            success, message = self.customer_service.update_customer(selected["id"], data)
            self.toast.show(message)
            if success:
                self.refresh()
            return success, message

        CustomerForm(self, "Edit Customer", submit, customer=selected)

    def _delete(self) -> None:
        selected = self.table.get_selected()
        if not selected:
            self.toast.show("Select a customer to delete.")
            return
        success, message = self.customer_service.delete_customer(selected["id"])
        self.toast.show(message)
        if success:
            self.refresh()
