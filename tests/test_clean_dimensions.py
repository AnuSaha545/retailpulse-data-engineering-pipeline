
import pandas as pd

from src.transformation.clean_dimensions import clean_dimensions


def test_customer_fields_are_cleaned():
    customers = pd.DataFrame([
        {
            "customer_id": " C001 ",
            "customer_name": "  Anu Saha  ",
            "city": None,
            "region": "   ",
        }
    ])

    products = pd.DataFrame(columns=[
        "product_id",
        "product_name",
        "category",
        "unit_cost",
    ])

    cleaned_customers, _ = clean_dimensions(customers, products)

    customer = cleaned_customers.iloc[0]

    assert customer["customer_id"] == "C001"
    assert customer["customer_name"] == "Anu Saha"
    assert customer["city"] == "Unknown"
    assert customer["region"] == "Unknown"


def test_product_fields_are_cleaned():
    customers = pd.DataFrame(columns=[
        "customer_id",
        "customer_name",
        "city",
        "region",
    ])

    products = pd.DataFrame([
        {
            "product_id": " P001 ",
            "product_name": "  Rice  ",
            "category": "   ",
            "unit_cost": "25.50",
        }
    ])

    _, cleaned_products = clean_dimensions(customers, products)

    product = cleaned_products.iloc[0]

    assert product["product_id"] == "P001"
    assert product["product_name"] == "Rice"
    assert product["category"] == "Unknown"
    assert product["unit_cost"] == 25.50


def test_invalid_products_are_removed():
    customers = pd.DataFrame(columns=[
        "customer_id",
        "customer_name",
        "city",
        "region",
    ])

    products = pd.DataFrame([
        {
            "product_id": "P001",
            "product_name": "Valid Product",
            "category": "Food",
            "unit_cost": "10",
        },
        {
            "product_id": " ",
            "product_name": "Missing ID",
            "category": "Food",
            "unit_cost": "10",
        },
        {
            "product_id": "P003",
            "product_name": " ",
            "category": "Food",
            "unit_cost": "10",
        },
        {
            "product_id": "P004",
            "product_name": "Negative Cost",
            "category": "Food",
            "unit_cost": "-5",
        },
        {
            "product_id": "P005",
            "product_name": "Invalid Cost",
            "category": "Food",
            "unit_cost": "abc",
        },
    ])

    _, cleaned_products = clean_dimensions(customers, products)

    assert len(cleaned_products) == 1
    assert cleaned_products.iloc[0]["product_id"] == "P001"
