-- Example SQL model for a cleaned order table.
CREATE TABLE IF NOT EXISTS cleaned_orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    order_date DATE NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    status TEXT NOT NULL,
    revenue NUMERIC(14, 2) NOT NULL
);

-- Monthly business summary
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(revenue), 2) AS revenue
FROM cleaned_orders
WHERE lower(status) = 'completed'
GROUP BY strftime('%Y-%m', order_date)
ORDER BY order_month;
