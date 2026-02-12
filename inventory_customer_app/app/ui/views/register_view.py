from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class RegisterView(ttk.Frame):
    def __init__(self, master: tk.Widget, on_register: Callable[[str, str], None], on_back: Callable[[], None]) -> None:
        super().__init__(master)
        self.on_register = on_register
        self.on_back = on_back
        self._build()

    def _build(self) -> None:
        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(container, text="Register", style="Header.TLabel").pack(pady=10)

        self.error_label = ttk.Label(container, text="", foreground="red")
        self.error_label.pack()

        ttk.Label(container, text="Email").pack(anchor="w")
        self.email_entry = ttk.Entry(container, width=32)
        self.email_entry.pack(pady=4)

        ttk.Label(container, text="Password").pack(anchor="w")
        self.password_entry = ttk.Entry(container, show="*", width=32)
        self.password_entry.pack(pady=4)

        ttk.Button(container, text="Create Account", style="Primary.TButton", command=self._submit).pack(
            pady=10, fill="x"
        )
        ttk.Button(container, text="Back to Login", command=self.on_back).pack(pady=4, fill="x")

    def _submit(self) -> None:
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not email or not password:
            self.error_label.config(text="Email and password are required.")
            return
        self.error_label.config(text="")
        self.on_register(email, password)
