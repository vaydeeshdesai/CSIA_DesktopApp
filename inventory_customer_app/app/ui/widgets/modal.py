from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class ModalDialog(tk.Toplevel):
    def __init__(self, parent: tk.Widget, title: str) -> None:
        super().__init__(parent)
        self.title(title)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.resizable(False, False)
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True, padx=16, pady=16)

    def close(self) -> None:
        self.grab_release()
        self.destroy()
