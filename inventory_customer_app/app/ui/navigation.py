from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class NavigationFrame(ttk.Frame):
    def __init__(self, master: tk.Widget, on_nav: Callable[[str], None]) -> None:
        super().__init__(master, style="Sidebar.TFrame")
        self.on_nav = on_nav
        self._build()

    def _build(self) -> None:
        buttons = [
            ("Dashboard", "dashboard"),
            ("Products", "products"),
            ("Customers", "customers"),
            ("Orders", "orders"),
            ("Analytics", "analytics"),
            ("Logout", "logout"),
        ]
        for text, key in buttons:
            btn = ttk.Button(self, text=text, style="Sidebar.TButton", command=self._make_command(key))
            btn.pack(fill="x", padx=10, pady=6)

    def _make_command(self, key: str) -> Callable[[], None]:
        return lambda: self.on_nav(key)
