import pandas as pd

from src.transformation.order_validation import validate_orders


def test_valid_order_has_no_rejection_reason():
    orders = pd.DataFrame([
        {
            "order_id": "O001",
            "customer_id": "C001",
            "product_id": "P001",
            "order_date": pd.Timestamp("2026-01-01").date(),
            "quantity": 2,
            "unit_price": 100.0,
        }
    ])

    reasons = validate_orders(
        orders,
        customer_ids={"C001"},
        product_ids={"P001"},
    )

    assert reasons == [""]


def test_invalid_order_returns_rejection_reasons():
    orders = pd.DataFrame([
        {
            "order_id": "O002",
            "customer_id": "C999",
            "product_id": "P999",
            "order_date": pd.NaT,
            "quantity": 0,
            "unit_price": -10.0,
        }
    ])

    reasons = validate_orders(
        orders,
        customer_ids={"C001"},
        product_ids={"P001"},
    )

    reason = reasons[0]

    assert "Unknown customer_id" in reason
    assert "Unknown product_id" in reason
    assert "Invalid order_date" in reason
    assert "Invalid quantity" in reason
    assert "Invalid unit_price" in reason

def test_missing_order_id_is_rejected():
    orders = pd.DataFrame([
        {
            "order_id": "",
            "customer_id": "C001",
            "product_id": "P001",
            "order_date": pd.Timestamp("2026-01-01").date(),
            "quantity": 2,
            "unit_price": 100.0,
        }
    ])

    reasons = validate_orders(
        orders,
        customer_ids={"C001"},
        product_ids={"P001"},
    )

    assert "Missing order_id" in reasons[0]


def test_missing_customer_and_product_ids_are_rejected():
    orders = pd.DataFrame([
        {
            "order_id": "O003",
            "customer_id": "",
            "product_id": "",
            "order_date": pd.Timestamp("2026-01-01").date(),
            "quantity": 2,
            "unit_price": 100.0,
        }
    ])

    reasons = validate_orders(
        orders,
        customer_ids={"C001"},
        product_ids={"P001"},
    )

    assert "Missing customer_id" in reasons[0]
    assert "Missing product_id" in reasons[0]   

def test_null_business_keys_are_rejected():
    orders = pd.DataFrame([
        {
            "order_id": None,
            "customer_id": None,
            "product_id": float("nan"),
            "order_date": pd.Timestamp("2026-01-01").date(),
            "quantity": 2,
            "unit_price": 100.0,
        }
    ])

    reasons = validate_orders(
        orders,
        customer_ids={"C001"},
        product_ids={"P001"},
    )

    reason = reasons[0]

    assert "Missing order_id" in reason
    assert "Missing customer_id" in reason
    assert "Missing product_id" in reason 