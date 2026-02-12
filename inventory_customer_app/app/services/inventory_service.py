from __future__ import annotations

from datetime import datetime
import sqlite3
from typing import Any

from app.config import DATETIME_FORMAT
from app.repositories.product_repo import ProductRepository
from app.services.validation import validate_product


class InventoryService:
    def __init__(self) -> None:
        self._repo = ProductRepository()

    def list_products(self, **filters: Any) -> list[dict[str, Any]]:
        return self._repo.list_products(**filters)

    def list_categories(self) -> list[str]:
        return self._repo.list_categories()

    def create_product(self, data: dict[str, Any]) -> tuple[bool, str]:
        is_valid, errors = validate_product(data)
        if not is_valid:
            return False, " ".join(errors)
        data["created_at"] = datetime.now().strftime(DATETIME_FORMAT)
        try:
            self._repo.create(data)
            return True, "Product created."
        except sqlite3.IntegrityError:
            return False, "SKU must be unique."

    def update_product(self, product_id: int, data: dict[str, Any]) -> tuple[bool, str]:
        is_valid, errors = validate_product(data)
        if not is_valid:
            return False, " ".join(errors)
        try:
            self._repo.update(product_id, data)
            return True, "Product updated."
        except sqlite3.IntegrityError:
            return False, "SKU must be unique."

    def delete_product(self, product_id: int) -> tuple[bool, str]:
        self._repo.delete(product_id)
        return True, "Product deleted."
