\getenv reader_password SHOP_READER_PASSWORD
BEGIN;
REVOKE ALL ON DATABASE synthetic_shop FROM PUBLIC;
REVOKE ALL ON SCHEMA public, shop FROM PUBLIC;
CREATE ROLE shop_reader LOGIN PASSWORD :'reader_password'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT CONNECT ON DATABASE synthetic_shop TO shop_reader;
GRANT USAGE ON SCHEMA shop TO shop_reader;
GRANT SELECT ON shop.customers, shop.products, shop.orders,
                shop.order_items, shop.payments TO shop_reader;
ALTER ROLE shop_reader SET default_transaction_read_only = on;
ALTER ROLE shop_reader SET statement_timeout = '5s';
ALTER ROLE shop_reader SET lock_timeout = '1s';
ALTER ROLE shop_reader SET search_path = pg_catalog;
COMMIT;
