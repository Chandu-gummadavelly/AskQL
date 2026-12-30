-- Additional cases keep the four Hyderabad winners unchanged.
BEGIN;
INSERT INTO shop.customers VALUES (5, NULL);
INSERT INTO shop.products VALUES (5, 'Cable');
INSERT INTO shop.orders VALUES
    (5, 1, '2025-10-31 23:59:59.999999+05:30', 'completed', 'Hyderabad'),
    (6, 1, '2025-12-01 00:00:00+05:30', 'completed', 'Hyderabad'),
    (7, 3, '2025-11-15 12:00+05:30', 'cancelled', 'Hyderabad'),
    (8, 5, '2025-11-01 00:00:00+05:30', 'completed', 'Mumbai'),
    (9, 5, '2025-11-30 23:59:59.999999+05:30', 'completed', 'Mumbai');
INSERT INTO shop.order_items VALUES
    (5, 1, 4, 99, 9000), (6, 1, 4, 99, 9000), (7, 1, 1, 99, 9000),
    (8, 1, 2, 2, 100), (8, 2, 5, 3, 100), (9, 1, 2, 1, 100);
-- Two charge records for one line are a deliberate fanout trap.
INSERT INTO shop.payments VALUES
    (1, 1, 'charge', 5000), (2, 1, 'charge', 7000),
    (3, 2, 'charge', 2000), (4, 3, 'charge', 6000),
    (5, 4, 'charge', 4000), (6, 4, 'refund', 500);
COMMIT;
