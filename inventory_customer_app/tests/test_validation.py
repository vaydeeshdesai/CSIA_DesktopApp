from app.services.validation import validate_product, validate_customer


def test_product_validation() -> None:
    ok, errors = validate_product({"sku": "", "name": "", "unit_price": -1, "quantity": -5, "reorder_level": -1})
    assert not ok
    assert "SKU is required." in errors
    assert "Product name is required." in errors

    ok, errors = validate_product({"sku": "SKU-1", "name": "Item", "unit_price": 1, "quantity": 1, "reorder_level": 0})
    assert ok
    assert not errors


def test_customer_validation() -> None:
    ok, errors = validate_customer({"customer_code": "", "full_name": ""})
    assert not ok
    assert "Customer code is required." in errors
    assert "Full name is required." in errors

    ok, errors = validate_customer({"customer_code": "C1", "full_name": "Test", "email": "bad"})
    assert not ok
    assert "Email format is invalid." in errors

    ok, errors = validate_customer({"customer_code": "C2", "full_name": "Test", "email": "a@b.com"})
    assert ok
