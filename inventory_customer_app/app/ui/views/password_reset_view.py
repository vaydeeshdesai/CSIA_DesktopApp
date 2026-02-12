from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class PasswordResetView(ttk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        on_reset: Callable[[str, str, str], None],
        on_back: Callable[[], None],
        on_generate_code: Callable[[str], None],
    ) -> None:
        super().__init__(master)
        self.on_reset = on_reset
        self.on_back = on_back
        self.on_generate_code = on_generate_code
        self._build()

    def _build(self) -> None:
        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(container, text="Password Reset", style="Header.TLabel").pack(pady=10)

        self.error_label = ttk.Label(container, text="", foreground="red")
        self.error_label.pack()

        ttk.Label(container, text="Email").pack(anchor="w")
        self.email_entry = ttk.Entry(container, width=32)
        self.email_entry.pack(pady=4)

        ttk.Button(container, text="Generate Reset Code", command=self._generate).pack(
            pady=6, fill="x"
        )

        ttk.Label(container, text="Reset Code").pack(anchor="w")
        self.code_entry = ttk.Entry(container, width=32)
        self.code_entry.pack(pady=4)

        ttk.Label(container, text="New Password").pack(anchor="w")
        self.password_entry = ttk.Entry(container, show="*", width=32)
        self.password_entry.pack(pady=4)

        ttk.Button(container, text="Confirm Reset", style="Primary.TButton", command=self._submit).pack(
            pady=10, fill="x"
        )
        ttk.Button(container, text="Back to Login", command=self.on_back).pack(pady=4, fill="x")

    def _generate(self) -> None:
        email = self.email_entry.get().strip()
        if not email:
            self.error_label.config(text="Email is required.")
            return
        self.error_label.config(text="")
        self.on_generate_code(email)

    def _submit(self) -> None:
        email = self.email_entry.get().strip()
        code = self.code_entry.get().strip()
        new_password = self.password_entry.get().strip()
        if not (email and code and new_password):
            self.error_label.config(text="All fields are required.")
            return
        self.error_label.config(text="")
        self.on_reset(email, code, new_password)
