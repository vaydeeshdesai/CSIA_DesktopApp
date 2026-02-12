from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Customer:
    id: int
    customer_code: str
    full_name: str
    email: str | None
    phone: str | None
    address: str | None
    created_at: str
