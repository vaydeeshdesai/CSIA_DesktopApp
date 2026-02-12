from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Product:
    id: int
    sku: str
    name: str
    category: str | None
    unit_price: float
    quantity: int
    reorder_level: int
    created_at: str
