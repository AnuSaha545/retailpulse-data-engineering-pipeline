
from src.validation.pipeline_checks import evaluate_validation_counts


def valid_counts():
    return {
        "raw_orders": 1000,
        "staged_orders": 997,
        "rejected_orders": 3,
        "raw_customers": 100,
        "staged_customers": 100,
        "raw_products": 30,
        "staged_products": 30,
        "fact_sales": 997,
        "duplicate_fact_raw_row_ids": 0,
        "fact_missing_customer_refs": 0,
        "fact_missing_product_refs": 0,
        "fact_missing_date_refs": 0,
        "staging_orders_missing_keys": 0,
        "staging_customers_missing_keys": 0,
        "staging_products_missing_keys": 0,
    }


def test_valid_counts_return_no_errors():
    counts = valid_counts()

    errors = evaluate_validation_counts(counts)

    assert errors == []


def test_order_count_mismatch_returns_error():
    counts = valid_counts()
    counts["raw_orders"] = 1001

    errors = evaluate_validation_counts(counts)

    assert (
        "Raw orders must equal valid staging orders plus rejected orders."
        in errors
    )


def test_customer_count_mismatch_returns_error():
    counts = valid_counts()
    counts["staged_customers"] = 99

    errors = evaluate_validation_counts(counts)

    assert "Raw and staging customer counts do not match." in errors


def test_product_count_mismatch_returns_error():
    counts = valid_counts()
    counts["staged_products"] = 29

    errors = evaluate_validation_counts(counts)

    assert "Raw and staging product counts do not match." in errors


def test_fact_count_mismatch_returns_error():
    counts = valid_counts()
    counts["fact_sales"] = 996

    errors = evaluate_validation_counts(counts)

    assert "Staging orders and warehouse fact rows do not match." in errors


def test_data_quality_issues_return_errors():
    counts = valid_counts()
    counts["duplicate_fact_raw_row_ids"] = 2
    counts["fact_missing_customer_refs"] = 1

    errors = evaluate_validation_counts(counts)

    assert (
        "duplicate_fact_raw_row_ids found 2 invalid records."
        in errors
    )
    assert (
        "fact_missing_customer_refs found 1 invalid records."
        in errors
    )
