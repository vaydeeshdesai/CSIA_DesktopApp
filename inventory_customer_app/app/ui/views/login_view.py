from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class LoginView(ttk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        on_login: Callable[[str, str], None],
        on_register: Callable[[], None],
        on_reset: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.on_login = on_login
        self.on_register = on_register
        self.on_reset = on_reset
        self._build()

    def _build(self) -> None:
        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(container, text="Login", style="Header.TLabel").pack(pady=10)

        self.error_label = ttk.Label(container, text="", foreground="red")
        self.error_label.pack()

        ttk.Label(container, text="Email").pack(anchor="w")
        self.email_entry = ttk.Entry(container, width=32)
        self.email_entry.pack(pady=4)

        ttk.Label(container, text="Password").pack(anchor="w")
        self.password_entry = ttk.Entry(container, show="*", width=32)
        self.password_entry.pack(pady=4)

        ttk.Button(container, text="Login", style="Primary.TButton", command=self._submit).pack(pady=10, fill="x")
        ttk.Button(container, text="Register", command=self.on_register).pack(pady=4, fill="x")
        ttk.Button(container, text="Forgot Password", command=self.on_reset).pack(pady=4, fill="x")

    def _submit(self) -> None:
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not email or not password:
            self.error_label.config(text="Email and password are required.")
            return
        self.error_label.config(text="")
        self.on_login(email, password)
