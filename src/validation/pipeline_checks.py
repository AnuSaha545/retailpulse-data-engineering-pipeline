
import logging

from sqlalchemy import text

from src.database.connection import engine

logger = logging.getLogger(__name__)


def evaluate_validation_counts(counts):
    """
    Evaluate pipeline metrics and return a list of validation errors.
    This function does not connect to the database.
    """
    errors = []

    # Row-count reconciliation checks
    if counts["raw_orders"] != (
        counts["staged_orders"] + counts["rejected_orders"]
    ):
        errors.append(
            "Raw orders must equal valid staging orders plus rejected orders."
        )

    if counts["raw_customers"] != counts["staged_customers"]:
        errors.append(
            "Raw and staging customer counts do not match."
        )

    if counts["raw_products"] != counts["staged_products"]:
        errors.append(
            "Raw and staging product counts do not match."
        )

    if counts["staged_orders"] != counts["fact_sales"]:
        errors.append(
            "Staging orders and warehouse fact rows do not match."
        )

    # Data-quality checks: these metrics must be zero
    quality_checks = [
        "duplicate_fact_raw_row_ids",
        "fact_missing_customer_refs",
        "fact_missing_product_refs",
        "fact_missing_date_refs",
        "staging_orders_missing_keys",
        "staging_customers_missing_keys",
        "staging_products_missing_keys",
    ]

    for check_name in quality_checks:
        if counts[check_name] > 0:
            errors.append(
                f"{check_name} found {counts[check_name]} invalid records."
            )

    return errors


def validate_pipeline():
    checks = {
        # Row counts
        "raw_orders": "SELECT COUNT(*) FROM raw.orders",
        "staged_orders": "SELECT COUNT(*) FROM staging.orders",
        "rejected_orders": "SELECT COUNT(*) FROM staging.rejected_orders",
        "raw_customers": "SELECT COUNT(*) FROM raw.customers",
        "staged_customers": "SELECT COUNT(*) FROM staging.customers",
        "raw_products": "SELECT COUNT(*) FROM raw.products",
        "staged_products": "SELECT COUNT(*) FROM staging.products",
        "fact_sales": "SELECT COUNT(*) FROM warehouse.fact_sales",

        # Duplicate fact records
        "duplicate_fact_raw_row_ids": """
            SELECT COUNT(*) - COUNT(DISTINCT raw_row_id)
            FROM warehouse.fact_sales
        """,

        # Missing dimension references
        "fact_missing_customer_refs": """
            SELECT COUNT(*)
            FROM warehouse.fact_sales f
            LEFT JOIN warehouse.dim_customer c
                ON f.customer_key = c.customer_key
            WHERE c.customer_key IS NULL
        """,

        "fact_missing_product_refs": """
            SELECT COUNT(*)
            FROM warehouse.fact_sales f
            LEFT JOIN warehouse.dim_product p
                ON f.product_key = p.product_key
            WHERE p.product_key IS NULL
        """,

        "fact_missing_date_refs": """
            SELECT COUNT(*)
            FROM warehouse.fact_sales f
            LEFT JOIN warehouse.dim_date d
                ON f.date_key = d.date_key
            WHERE d.date_key IS NULL
        """,

        # Null or blank business keys in staging
        "staging_orders_missing_keys": """
            SELECT COUNT(*)
            FROM staging.orders
            WHERE order_id IS NULL OR TRIM(order_id) = ''
               OR customer_id IS NULL OR TRIM(customer_id) = ''
               OR product_id IS NULL OR TRIM(product_id) = ''
        """,

        "staging_customers_missing_keys": """
            SELECT COUNT(*)
            FROM staging.customers
            WHERE customer_id IS NULL OR TRIM(customer_id) = ''
        """,

        "staging_products_missing_keys": """
            SELECT COUNT(*)
            FROM staging.products
            WHERE product_id IS NULL OR TRIM(product_id) = ''
        """,
    }

    # Collect validation metrics from PostgreSQL
    with engine.connect() as conn:
        counts = {
            name: conn.execute(text(query)).scalar()
            for name, query in checks.items()
        }

    # Evaluate metrics separately from database access
    errors = evaluate_validation_counts(counts)

    # Log all validation metrics
    logger.info("Pipeline validation results:")

    for name, count in counts.items():
        logger.info("%s: %d", name, count)

    # Fail the pipeline if any check fails
    if errors:
        logger.error(
            "Pipeline validation failed: %s",
            "; ".join(errors)
        )

        raise RuntimeError(
            "Pipeline validation failed:\n- " + "\n- ".join(errors)
        )

    logger.info("Pipeline validation passed")


if __name__ == "__main__":
    validate_pipeline()
