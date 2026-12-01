SELECT
    d.year,
    d.month,
    SUM(f.sales_amount) AS total_revenue
FROM warehouse.fact_sales f
JOIN warehouse.dim_date d
    ON f.date_key = d.date_key
WHERE f.status = 'Completed'
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

SELECT
    p.category,
    SUM(f.sales_amount) AS total_revenue
FROM warehouse.fact_sales f
JOIN warehouse.dim_product p
    ON f.product_key = p.product_key
WHERE f.status = 'Completed'
GROUP BY p.category
ORDER BY total_revenue DESC;

SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    SUM(f.sales_amount) AS total_revenue
FROM warehouse.fact_sales f
JOIN warehouse.dim_customer c
    ON f.customer_key = c.customer_key
WHERE f.status = 'Completed'
GROUP BY
    c.customer_id,
    c.customer_name,
    c.city
ORDER BY total_revenue DESC
LIMIT 10;

SELECT
    status,
    COUNT(*) AS order_lines,
    SUM(quantity) AS units_sold,
    SUM(sales_amount) AS total_amount
FROM warehouse.fact_sales
GROUP BY status
ORDER BY order_lines DESC;