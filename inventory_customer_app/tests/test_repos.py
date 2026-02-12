import pytest

# pylint: disable=redefined-outer-name

from app.database.connection import get_connection
from app.database.migrations import init_db
from app.services.inventory_service import InventoryService
from app.services.customer_service import CustomerService


@pytest.fixture()
def db_env(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("APP_DB_PATH", str(db_path))
    init_db()
    # Clear seeded data
    with get_connection() as conn:
        conn.execute("DELETE FROM order_items")
        conn.execute("DELETE FROM orders")
        conn.execute("DELETE FROM products")
        conn.execute("DELETE FROM customers")
    yield


def test_unique_product_sku(db_env) -> None:
    _ = db_env
    service = InventoryService()
    data = {
        "sku": "SKU-TEST",
        "name": "Test",
        "category": "Cat",
        "unit_price": 10,
        "quantity": 5,
        "reorder_level": 1,
    }
    ok, _ = service.create_product(data)
    assert ok
    ok, message = service.create_product(data)
    assert not ok
    assert "unique" in message.lower()


def test_unique_customer_code(db_env) -> None:
    _ = db_env
    service = CustomerService()
    data = {
        "customer_code": "C-001",
        "full_name": "Test User",
        "email": "test@example.com",
        "phone": "123",
        "address": "Somewhere",
    }
    ok, _ = service.create_customer(data)
    assert ok
    ok, message = service.create_customer(data)
    assert not ok
    assert "unique" in message.lower()
