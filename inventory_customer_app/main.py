from __future__ import annotations

import tkinter as tk

from app.database.migrations import init_db
from app.ui.app_window import AppWindow


def main() -> None:
    init_db()
    root = tk.Tk()
    app = AppWindow(root)
    app.run()


if __name__ == "__main__":
    main()
