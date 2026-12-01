
import logging

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine
from src.transformation.clean_dimensions import clean_dimensions
from src.transformation.order_validation import validate_orders

logger = logging.getLogger(__name__)


def build_staging():
    with engine.begin() as conn:
        # Clear previous staging run so reruns don't duplicate data
        conn.execute(text("""
            TRUNCATE TABLE
                staging.orders,
                staging.customers,
                staging.products,
                staging.rejected_orders
        """))

        # Read raw tables
        orders = pd.read_sql_query(
            "SELECT * FROM raw.orders", conn
        )
        customers = pd.read_sql_query(
            "SELECT * FROM raw.customers", conn
        )
        products = pd.read_sql_query(
            "SELECT * FROM raw.products", conn
        )

        # Clean customers and products
        customers, products = clean_dimensions(
            customers,
            products,
        )

        # Clean orders
        orders["order_id"] = orders["order_id"].str.strip()
        orders["customer_id"] = orders["customer_id"].str.strip()
        orders["product_id"] = orders["product_id"].str.strip()

        orders["status"] = (
            orders["status"].fillna("Unknown").str.strip().str.title()
        )

        orders["order_date"] = pd.to_datetime(
            orders["order_date"],
            errors="coerce"
        ).dt.date

        orders["quantity"] = pd.to_numeric(
            orders["quantity"],
            errors="coerce"
        )

        orders["unit_price"] = pd.to_numeric(
            orders["unit_price"],
            errors="coerce"
        )

        # Create valid customer and product ID sets
        customer_ids = set(customers["customer_id"])
        product_ids = set(products["product_id"])

        # Validate orders using the separate validation function
        orders["rejection_reason"] = validate_orders(
            orders,
            customer_ids,
            product_ids,
        )

        # Separate valid and rejected orders
        rejected = orders[
            orders["rejection_reason"] != ""
        ].copy()

        valid_orders = orders[
            orders["rejection_reason"] == ""
        ].copy()

        # Select rejected order columns
        rejected = rejected[
            [
                "raw_row_id",
                "order_id",
                "rejection_reason",
                "batch_id",
                "source_file",
            ]
        ]

        # Convert valid quantities to integers
        valid_orders["quantity"] = (
            valid_orders["quantity"].astype(int)
        )

        # Select valid order columns
        valid_orders = valid_orders[
            [
                "order_id",
                "customer_id",
                "product_id",
                "order_date",
                "quantity",
                "unit_price",
                "status",
                "batch_id",
                "source_file",
                "raw_row_id",
            ]
        ]

        # Select customer columns
        customers = customers[
            [
                "customer_id",
                "customer_name",
                "city",
                "region",
                "batch_id",
                "source_file",
                "raw_row_id",
            ]
        ]

        # Select product columns
        products = products[
            [
                "product_id",
                "product_name",
                "category",
                "unit_cost",
                "batch_id",
                "source_file",
                "raw_row_id",
            ]
        ]

        # Load cleaned data into staging
        valid_orders.to_sql(
            "orders",
            conn,
            schema="staging",
            if_exists="append",
            index=False,
        )

        customers.to_sql(
            "customers",
            conn,
            schema="staging",
            if_exists="append",
            index=False,
        )

        products.to_sql(
            "products",
            conn,
            schema="staging",
            if_exists="append",
            index=False,
        )

        rejected.to_sql(
            "rejected_orders",
            conn,
            schema="staging",
            if_exists="append",
            index=False,
        )

    # Log staging results
    logger.info("Staging orders loaded: %d", len(valid_orders))
    logger.info("Rejected orders: %d", len(rejected))
    logger.info("Customers loaded: %d", len(customers))
    logger.info("Products loaded: %d", len(products))


if __name__ == "__main__":
    build_staging()
