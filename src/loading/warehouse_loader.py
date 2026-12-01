import logging

from sqlalchemy import text
from src.database.connection import engine

logger = logging.getLogger(__name__)

def load_warehouse():
    with engine.begin() as conn:
        # Refresh the fact table before loading current staging data
        conn.execute(text(""" TRUNCATE TABLE warehouse.fact_sales RESTART IDENTITY """))

        # 1. Load customer dimension
        conn.execute(text("""
            INSERT INTO warehouse.dim_customer (
                customer_id,
                customer_name,
                city,
                region
            )
            SELECT DISTINCT
                customer_id,
                customer_name,
                city,
                region
            FROM staging.customers
            ON CONFLICT (customer_id)
            DO UPDATE SET
                customer_name = EXCLUDED.customer_name,
                city = EXCLUDED.city,
                region = EXCLUDED.region;
        """))

        # 2. Load product dimension
        conn.execute(text("""
            INSERT INTO warehouse.dim_product (
                product_id,
                product_name,
                category,
                unit_cost
            )
            SELECT DISTINCT
                product_id,
                product_name,
                category,
                unit_cost
            FROM staging.products
            ON CONFLICT (product_id)
            DO UPDATE SET
                product_name = EXCLUDED.product_name,
                category = EXCLUDED.category,
                unit_cost = EXCLUDED.unit_cost;
        """))

        # 3. Load date dimension
        conn.execute(text("""
            INSERT INTO warehouse.dim_date (
                date_key,
                full_date,
                year,
                quarter,
                month,
                month_name,
                day,
                day_of_week
            )
            SELECT DISTINCT
                TO_CHAR(order_date, 'YYYYMMDD')::INTEGER,
                order_date,
                EXTRACT(YEAR FROM order_date)::INTEGER,
                EXTRACT(QUARTER FROM order_date)::INTEGER,
                EXTRACT(MONTH FROM order_date)::INTEGER,
                TO_CHAR(order_date, 'Month'),
                EXTRACT(DAY FROM order_date)::INTEGER,
                EXTRACT(ISODOW FROM order_date)::INTEGER
            FROM staging.orders
            ON CONFLICT (date_key)
            DO NOTHING;
        """))

        # 4. Load sales fact table
        conn.execute(text("""
            INSERT INTO warehouse.fact_sales (
                order_id,
                customer_key,
                product_key,
                date_key,
                quantity,
                unit_price,
                sales_amount,
                status,
                raw_row_id,
                batch_id,
                source_file
            )
            SELECT
                o.order_id,
                c.customer_key,
                p.product_key,
                TO_CHAR(o.order_date, 'YYYYMMDD')::INTEGER,
                o.quantity,
                o.unit_price,
                o.quantity * o.unit_price,
                o.status,
                o.raw_row_id,
                o.batch_id,
                o.source_file
            FROM staging.orders o
            JOIN warehouse.dim_customer c
                ON o.customer_id = c.customer_id
            JOIN warehouse.dim_product p
                ON o.product_id = p.product_id
            ON CONFLICT (raw_row_id)
            DO UPDATE SET
                customer_key = EXCLUDED.customer_key,
                product_key = EXCLUDED.product_key,
                date_key = EXCLUDED.date_key,
                quantity = EXCLUDED.quantity,
                unit_price = EXCLUDED.unit_price,
                sales_amount = EXCLUDED.sales_amount,
                status = EXCLUDED.status,
                batch_id = EXCLUDED.batch_id,
                source_file = EXCLUDED.source_file;
        """))

    logger.info("Warehouse dimensions and fact table loaded successfully")

if __name__ == "__main__":
    load_warehouse()