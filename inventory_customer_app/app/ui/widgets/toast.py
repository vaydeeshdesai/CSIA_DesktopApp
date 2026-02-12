from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class ToastManager:
    def __init__(self, root: tk.Misc) -> None:
        self.root = root
        self.label = ttk.Label(root, text="", anchor="center")
        self.label.pack(side="bottom", fill="x")
        self._after_id: str | None = None

    def show(self, message: str, duration_ms: int = 3000) -> None:
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self.label.config(text=message)
        self._after_id = self.root.after(duration_ms, self.clear)

    def clear(self) -> None:
        self.label.config(text="")
        self._after_id = None
