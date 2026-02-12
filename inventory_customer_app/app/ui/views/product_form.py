from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable

from app.ui.widgets.modal import ModalDialog


class ProductForm(ModalDialog):
    def __init__(
        self,
        parent: tk.Widget,
        title: str,
        on_submit: Callable[[dict[str, Any]], tuple[bool, str]],
        product: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(parent, title)
        self.on_submit = on_submit
        self.product = product or {}
        self._build()

    def _build(self) -> None:
        self.error_label = ttk.Label(self.container, text="", foreground="red")
        self.error_label.pack(anchor="w")

        self.entries: dict[str, ttk.Entry] = {}
        fields = [
            ("sku", "SKU"),
            ("name", "Name"),
            ("category", "Category"),
            ("unit_price", "Unit Price"),
            ("quantity", "Quantity"),
            ("reorder_level", "Reorder Level"),
        ]
        for key, label in fields:
            ttk.Label(self.container, text=label).pack(anchor="w")
            entry = ttk.Entry(self.container, width=32)
            entry.insert(0, str(self.product.get(key, "")))
            entry.pack(pady=4)
            self.entries[key] = entry

        ttk.Button(self.container, text="Save", style="Primary.TButton", command=self._submit).pack(pady=8, fill="x")

    def _submit(self) -> None:
        data: dict[str, Any] = {key: entry.get().strip() for key, entry in self.entries.items()}
        self.error_label.config(text="")
        success, message = self.on_submit(data)
        if success:
            self.close()
        else:
            self.error_label.config(text=message)
