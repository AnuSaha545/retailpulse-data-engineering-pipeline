
import pandas as pd


def clean_dimensions(customers, products):
    # Work on copies so the original DataFrames are not modified
    customers = customers.copy()
    products = products.copy()

    # Clean customer fields
    customers["customer_id"] = (
        customers["customer_id"].fillna("").astype(str).str.strip()
    )

    customers["customer_name"] = (
        customers["customer_name"].fillna("").astype(str).str.strip()
    )

    customers["city"] = (
        customers["city"].fillna("Unknown").astype(str).str.strip()
    )

    customers["region"] = (
        customers["region"].fillna("Unknown").astype(str).str.strip()
    )

    customers.loc[
        customers["city"] == "", "city"
    ] = "Unknown"

    customers.loc[
        customers["region"] == "", "region"
    ] = "Unknown"

    # Clean product fields
    products["product_id"] = (
        products["product_id"].fillna("").astype(str).str.strip()
    )

    products["product_name"] = (
        products["product_name"].fillna("").astype(str).str.strip()
    )

    products["category"] = (
        products["category"].fillna("Unknown").astype(str).str.strip()
    )

    products.loc[
        products["category"] == "", "category"
    ] = "Unknown"

    products["unit_cost"] = pd.to_numeric(
        products["unit_cost"],
        errors="coerce"
    )

    # Remove products with missing keys, names, or invalid costs
    products = products[
        products["product_id"].ne("")
        & products["product_name"].ne("")
        & products["unit_cost"].notna()
        & products["unit_cost"].ge(0)
    ].copy()

    return customers, products
