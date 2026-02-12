from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderItem:
    id: int | None
    order_id: int | None
    product_id: int
    quantity: int
    unit_price: float
    line_total: float


@dataclass
class Order:
    id: int
    order_number: str
    customer_id: int
    order_date: str
    total_amount: float
    created_at: str
    items: List[OrderItem] = field(default_factory=list)
