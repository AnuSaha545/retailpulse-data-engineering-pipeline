CREATE TABLE IF NOT EXISTS staging.orders (
    order_id TEXT,
    customer_id TEXT,
    product_id TEXT,
    order_date DATE,
    quantity INTEGER,
    unit_price NUMERIC(10, 2),
    status TEXT,
    batch_id TEXT,
    source_file TEXT,
    raw_row_id BIGINT
);

CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id TEXT,
    customer_name TEXT,
    city TEXT,
    region TEXT,
    batch_id TEXT,
    source_file TEXT,
    raw_row_id BIGINT
);

CREATE TABLE IF NOT EXISTS staging.products (
    product_id TEXT,
    product_name TEXT,
    category TEXT,
    unit_cost NUMERIC(10, 2),
    batch_id TEXT,
    source_file TEXT,
    raw_row_id BIGINT
);

CREATE TABLE IF NOT EXISTS staging.rejected_orders (
    raw_row_id BIGINT,
    order_id TEXT,
    rejection_reason TEXT,
    batch_id TEXT,
    source_file TEXT,
    rejected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);