from __future__ import annotations

import re
from typing import Any

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))


def validate_product(data: dict[str, Any]) -> tuple[bool, list[str]]:
    errors = []
    if not data.get("sku"):
        errors.append("SKU is required.")
    if not data.get("name"):
        errors.append("Product name is required.")
    try:
        price = float(data.get("unit_price", 0))
        if price < 0:
            errors.append("Unit price must be >= 0.")
    except ValueError:
        errors.append("Unit price must be a number.")
    try:
        qty = int(data.get("quantity", 0))
        if qty < 0:
            errors.append("Quantity must be >= 0.")
    except ValueError:
        errors.append("Quantity must be an integer.")
    try:
        reorder = int(data.get("reorder_level", 0))
        if reorder < 0:
            errors.append("Reorder level must be >= 0.")
    except ValueError:
        errors.append("Reorder level must be an integer.")
    return len(errors) == 0, errors


def validate_customer(data: dict[str, Any]) -> tuple[bool, list[str]]:
    errors = []
    if not data.get("customer_code"):
        errors.append("Customer code is required.")
    if not data.get("full_name"):
        errors.append("Full name is required.")
    email = data.get("email")
    if email and not validate_email(email):
        errors.append("Email format is invalid.")
    return len(errors) == 0, errors


def validate_order_items(items: list[dict[str, Any]]) -> tuple[bool, list[str]]:
    errors = []
    if not items:
        errors.append("Order must include at least one item.")
    for item in items:
        if item["quantity"] <= 0:
            errors.append("Quantity must be greater than 0.")
    return len(errors) == 0, errors
