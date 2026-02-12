import pytest

# pylint: disable=redefined-outer-name

from app.database.connection import get_connection
from app.database.migrations import init_db
from app.services.inventory_service import InventoryService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.analytics_service import AnalyticsService


@pytest.fixture()
def db_env(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("APP_DB_PATH", str(db_path))
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM order_items")
        conn.execute("DELETE FROM orders")
        conn.execute("DELETE FROM products")
        conn.execute("DELETE FROM customers")
    yield


def test_order_creation_decrements_inventory(db_env) -> None:
    _ = db_env
    inventory = InventoryService()
    customers = CustomerService()
    orders = OrderService()

    product = {
        "sku": "SKU-1",
        "name": "Item",
        "category": "Cat",
        "unit_price": 10,
        "quantity": 10,
        "reorder_level": 0,
    }
    ok, _ = inventory.create_product(product)
    assert ok

    customer = {
        "customer_code": "C-1",
        "full_name": "Buyer",
        "email": "buyer@example.com",
        "phone": "111",
        "address": "Addr",
    }
    ok, _ = customers.create_customer(customer)
    assert ok

    products = inventory.list_products()
    customers_list = customers.list_customers()
    product_id = products[0]["id"]
    customer_id = customers_list[0]["id"]

    ok, message = orders.create_order(customer_id, [{"product_id": product_id, "quantity": 3}])
    assert ok, message

    updated = inventory.list_products()[0]
    assert updated["quantity"] == 7


def test_analytics_queries(db_env) -> None:
    _ = db_env
    inventory = InventoryService()
    customers = CustomerService()
    orders = OrderService()
    analytics = AnalyticsService()

    inventory.create_product(
        {
            "sku": "A",
            "name": "ProdA",
            "category": "Cat",
            "unit_price": 5,
            "quantity": 50,
            "reorder_level": 0,
        }
    )
    inventory.create_product(
        {
            "sku": "B",
            "name": "ProdB",
            "category": "Cat",
            "unit_price": 10,
            "quantity": 50,
            "reorder_level": 0,
        }
    )

    customers.create_customer(
        {
            "customer_code": "C1",
            "full_name": "Cust1",
            "email": "c1@example.com",
            "phone": "",
            "address": "",
        }
    )
    customers.create_customer(
        {
            "customer_code": "C2",
            "full_name": "Cust2",
            "email": "c2@example.com",
            "phone": "",
            "address": "",
        }
    )

    prod_ids = [p["id"] for p in inventory.list_products()]
    cust_ids = [c["id"] for c in customers.list_customers()]

    orders.create_order(cust_ids[0], [{"product_id": prod_ids[0], "quantity": 5}])
    orders.create_order(cust_ids[1], [{"product_id": prod_ids[1], "quantity": 3}])

    top_products = analytics.top_products()
    assert len(top_products) >= 2
    assert top_products[0]["units_sold"] >= top_products[1]["units_sold"]

    top_customers = analytics.top_customers()
    assert len(top_customers) >= 2
    assert top_customers[0]["total_spend"] >= top_customers[1]["total_spend"]

    frequency = analytics.purchase_frequency()
    assert any(f["order_count"] >= 1 for f in frequency)
