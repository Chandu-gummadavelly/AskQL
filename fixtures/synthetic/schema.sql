BEGIN;
CREATE SCHEMA shop;
CREATE TABLE shop.customers (
    id integer PRIMARY KEY,
    home_city text
);
CREATE TABLE shop.products (
    id integer PRIMARY KEY,
    name text NOT NULL
);
CREATE TABLE shop.orders (
    id integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES shop.customers(id),
    placed_at timestamptz NOT NULL,
    status text NOT NULL CHECK (status IN ('completed', 'cancelled')),
    delivery_city text NOT NULL
);
CREATE TABLE shop.order_items (
    order_id integer REFERENCES shop.orders(id),
    line_no integer CHECK (line_no > 0),
    product_id integer NOT NULL REFERENCES shop.products(id),
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(12,2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (order_id, line_no)
);
CREATE TABLE shop.payments (
    id integer PRIMARY KEY,
    order_id integer NOT NULL REFERENCES shop.orders(id),
    kind text NOT NULL CHECK (kind IN ('charge', 'refund')),
    amount numeric(12,2) NOT NULL CHECK (amount > 0)
);
COMMIT;
