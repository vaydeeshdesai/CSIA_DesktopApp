from __future__ import annotations

from datetime import datetime, timedelta
import sqlite3
from typing import Any

from app.config import DATE_FORMAT, DATETIME_FORMAT
from app.repositories.customer_repo import CustomerRepository
from app.services.validation import validate_customer


class CustomerService:
    def __init__(self) -> None:
        self._repo = CustomerRepository()

    def list_customers(self, recent_days: int | None = None) -> list[dict[str, Any]]:
        if recent_days:
            since_date = (datetime.now() - timedelta(days=recent_days)).strftime(DATE_FORMAT)
            return self._repo.list_recent_purchasers(since_date)
        return self._repo.list_customers()

    def create_customer(self, data: dict[str, Any]) -> tuple[bool, str]:
        is_valid, errors = validate_customer(data)
        if not is_valid:
            return False, " ".join(errors)
        data["created_at"] = datetime.now().strftime(DATETIME_FORMAT)
        try:
            self._repo.create(data)
            return True, "Customer created."
        except sqlite3.IntegrityError:
            return False, "Customer code must be unique."

    def update_customer(self, customer_id: int, data: dict[str, Any]) -> tuple[bool, str]:
        is_valid, errors = validate_customer(data)
        if not is_valid:
            return False, " ".join(errors)
        try:
            self._repo.update(customer_id, data)
            return True, "Customer updated."
        except sqlite3.IntegrityError:
            return False, "Customer code must be unique."

    def delete_customer(self, customer_id: int) -> tuple[bool, str]:
        self._repo.delete(customer_id)
        return True, "Customer deleted."
