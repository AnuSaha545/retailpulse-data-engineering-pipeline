
import pandas as pd


def is_missing_or_blank(value):
    if pd.isna(value):
        return True

    if isinstance(value, str) and value.strip() == "":
        return True

    return False


def validate_orders(orders, customer_ids, product_ids):
    reasons = []

    for _, row in orders.iterrows():
        row_reasons = []

        # Validate order ID
        if is_missing_or_blank(row["order_id"]):
            row_reasons.append("Missing order_id")

        # Validate customer ID
        if is_missing_or_blank(row["customer_id"]):
            row_reasons.append("Missing customer_id")
        elif row["customer_id"] not in customer_ids:
            row_reasons.append("Unknown customer_id")

        # Validate product ID
        if is_missing_or_blank(row["product_id"]):
            row_reasons.append("Missing product_id")
        elif row["product_id"] not in product_ids:
            row_reasons.append("Unknown product_id")

        # Validate order date
        if pd.isna(row["order_date"]):
            row_reasons.append("Invalid order_date")

        # Validate quantity
        if pd.isna(row["quantity"]) or row["quantity"] <= 0:
            row_reasons.append("Invalid quantity")

        # Validate unit price
        if pd.isna(row["unit_price"]) or row["unit_price"] < 0:
            row_reasons.append("Invalid unit_price")

        reasons.append("; ".join(row_reasons))

    return reasons