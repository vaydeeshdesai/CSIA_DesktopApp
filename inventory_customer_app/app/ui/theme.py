from __future__ import annotations

import tkinter as tk
from tkinter import ttk

PRIMARY = "#2B5CAB"
SECONDARY = "#F3F6FB"
ACCENT = "#2F8F83"
TEXT = "#1F2937"
DANGER = "#B91C1C"

FONT_BASE = ("Avenir", 11)
FONT_TITLE = ("Avenir", 16, "bold")


def apply_theme(root: tk.Tk) -> None:
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("TFrame", background=SECONDARY)
    style.configure("TLabel", background=SECONDARY, foreground=TEXT, font=FONT_BASE)
    style.configure("TButton", font=FONT_BASE, padding=6)
    style.configure("Primary.TButton", background=PRIMARY, foreground="white")
    style.map("Primary.TButton", background=[("active", "#244C8E")])

    style.configure("Sidebar.TFrame", background=PRIMARY)
    style.configure("Sidebar.TButton", background=PRIMARY, foreground="white", padding=8)
    style.map("Sidebar.TButton", background=[("active", "#244C8E")])

    style.configure("Treeview", font=FONT_BASE, rowheight=24)
    style.configure("Treeview.Heading", font=("Avenir", 11, "bold"))
    style.configure("Header.TLabel", font=FONT_TITLE, foreground=TEXT)
    style.configure("Card.TFrame", background="white", relief="raised", padding=12)
    style.configure("Card.TLabel", background="white", font=("Avenir", 12, "bold"))
    style.configure("Accent.TLabel", foreground=ACCENT, background="white", font=("Avenir", 12, "bold"))
