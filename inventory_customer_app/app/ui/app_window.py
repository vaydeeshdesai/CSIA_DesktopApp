from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from app.config import APP_NAME
from app.services.auth_service import AuthService
from app.services.inventory_service import InventoryService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.analytics_service import AnalyticsService
from app.ui.theme import apply_theme
from app.ui.navigation import NavigationFrame
from app.ui.widgets.toast import ToastManager
from app.ui.views.login_view import LoginView
from app.ui.views.register_view import RegisterView
from app.ui.views.password_reset_view import PasswordResetView
from app.ui.views.dashboard_view import DashboardView
from app.ui.views.products_view import ProductsView
from app.ui.views.customers_view import CustomersView
from app.ui.views.orders_view import OrdersView
from app.ui.views.analytics_view import AnalyticsView


class AppWindow:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1200x720")
        self.root.minsize(1000, 650)
        apply_theme(self.root)

        self.auth_service = AuthService()
        self.inventory_service = InventoryService()
        self.customer_service = CustomerService()
        self.order_service = OrderService()
        self.analytics_service = AnalyticsService()

        self.toast = ToastManager(self.root)

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        self.sidebar: NavigationFrame | None = None
        self.content_frame: ttk.Frame | None = None

        self.show_login()

    def run(self) -> None:
        self.root.mainloop()

    def _clear_main(self) -> None:
        for child in self.main_frame.winfo_children():
            child.destroy()

    def show_login(self) -> None:
        self._clear_main()
        LoginView(
            self.main_frame,
            on_login=self.handle_login,
            on_register=self.show_register,
            on_reset=self.show_password_reset,
        ).pack(fill="both", expand=True)

    def show_register(self) -> None:
        self._clear_main()
        RegisterView(
            self.main_frame,
            on_register=self.handle_register,
            on_back=self.show_login,
        ).pack(fill="both", expand=True)

    def show_password_reset(self) -> None:
        self._clear_main()
        PasswordResetView(
            self.main_frame,
            on_reset=self.handle_password_reset,
            on_back=self.show_login,
            on_generate_code=self.handle_generate_reset_code,
        ).pack(fill="both", expand=True)

    def show_main_app(self) -> None:
        self._clear_main()
        self.sidebar = NavigationFrame(self.main_frame, on_nav=self.handle_nav)
        self.sidebar.pack(side="left", fill="y")

        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(side="right", fill="both", expand=True, padx=12, pady=12)

        self.show_view("dashboard")

    def show_view(self, view_key: str) -> None:
        if not self.content_frame:
            return
        for child in self.content_frame.winfo_children():
            child.destroy()

        if view_key == "dashboard":
            DashboardView(self.content_frame, self.analytics_service).pack(fill="both", expand=True)
        elif view_key == "products":
            ProductsView(self.content_frame, self.inventory_service, self.toast).pack(fill="both", expand=True)
        elif view_key == "customers":
            CustomersView(self.content_frame, self.customer_service, self.toast).pack(fill="both", expand=True)
        elif view_key == "orders":
            OrdersView(
                self.content_frame,
                self.order_service,
                self.inventory_service,
                self.customer_service,
                self.toast,
            ).pack(fill="both", expand=True)
        elif view_key == "analytics":
            AnalyticsView(self.content_frame, self.analytics_service).pack(fill="both", expand=True)

    def handle_nav(self, key: str) -> None:
        if key == "logout":
            self.auth_service.logout()
            self.show_login()
            return
        self.show_view(key)

    def handle_login(self, email: str, password: str) -> None:
        success, message = self.auth_service.login(email, password)
        self.toast.show(message)
        if success:
            self.show_main_app()

    def handle_register(self, email: str, password: str) -> None:
        success, message = self.auth_service.register(email, password)
        self.toast.show(message)
        if success:
            self.show_login()

    def handle_generate_reset_code(self, email: str) -> None:
        success, message = self.auth_service.generate_reset_code(email)
        if success:
            self.toast.show(f"Reset code: {message}")
        else:
            self.toast.show(message)

    def handle_password_reset(self, email: str, code: str, new_password: str) -> None:
        success, message = self.auth_service.confirm_reset_code(email, code, new_password)
        self.toast.show(message)
        if success:
            self.show_login()
