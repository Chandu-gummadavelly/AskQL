-- Independent answer key. Use psycopg named bindings: city, role, metric.
-- Rank each product once, even if it has multiple order lines or payments.
WITH totals AS (
    SELECT p.id, p.name, SUM(i.quantity) AS units,
           SUM(i.quantity * i.unit_price) AS gross_revenue
    FROM shop.order_items AS i
    JOIN shop.orders AS o ON o.id = i.order_id
    JOIN shop.products AS p ON p.id = i.product_id
    JOIN shop.customers AS c ON c.id = o.customer_id
    WHERE o.status = 'completed'
      AND o.placed_at >= TIMESTAMPTZ '2025-11-01 00:00+05:30'
      AND o.placed_at <  TIMESTAMPTZ '2025-12-01 00:00+05:30'
      AND CASE %(role)s::text WHEN 'delivery' THEN o.delivery_city
                              WHEN 'home' THEN c.home_city END = %(city)s
    GROUP BY p.id, p.name
)
SELECT id, name, CASE %(metric)s::text WHEN 'units' THEN units
                                      WHEN 'revenue' THEN gross_revenue END AS value
FROM totals
ORDER BY value DESC, id;
