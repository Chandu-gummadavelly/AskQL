-- The core example. All times include the Asia/Kolkata offset. Prices are INR.
BEGIN;
INSERT INTO shop.customers VALUES
    (1, 'Pune'), (2, 'Pune'), (3, 'Hyderabad'), (4, 'Hyderabad');
INSERT INTO shop.products VALUES
    (1, 'Monitor'), (2, 'Cable'), (3, 'Headphones'), (4, 'Charger');
INSERT INTO shop.orders VALUES
    (1, 1, '2025-11-04 10:00+05:30', 'completed', 'Hyderabad'),
    (2, 2, '2025-11-11 10:00+05:30', 'completed', 'Hyderabad'),
    (3, 3, '2025-11-17 10:00+05:30', 'completed', 'Pune'),
    (4, 4, '2025-11-23 10:00+05:30', 'completed', 'Pune');
INSERT INTO shop.order_items (order_id, line_no, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 1, 12000), (2, 1, 2, 20, 100),
    (3, 1, 3, 2, 3000), (4, 1, 4, 8, 500);
COMMIT;
