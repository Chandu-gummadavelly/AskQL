"""Phase 0 acceptance tests. Only use the dedicated synthetic databases."""
import json
import os
from pathlib import Path

import psycopg
import pytest

ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / "evals/expected.json").read_text())
REFERENCE = (ROOT / "evals/reference.sql").read_text()


def connect(service, database, user, key, port):
    temp = os.getenv("ASKQL_TEST_ROOT")
    if temp:
        host, port = str(Path(temp) / service), 5432
        password = os.environ[key]
    else:
        host = "127.0.0.1"
        settings = dict(line.split("=", 1) for line in (ROOT / ".env").read_text().splitlines()
                        if line and not line.startswith("#"))
        password = settings[key]
    return psycopg.connect(host=host, port=port, dbname=database, user=user,
                           password=password, connect_timeout=4, autocommit=True)


@pytest.fixture
def shop():
    with connect("shop", "synthetic_shop", "shop_reader", "SHOP_READER_PASSWORD", 5433) as conn:
        yield conn


def rank(conn, role, metric, city="Hyderabad"):
    params = {"role": role, "metric": metric, "city": city}
    return conn.execute(REFERENCE, params).fetchall()


@pytest.mark.parametrize("role,metric,expected", CASES)
def test_four_interpretations(shop, role, metric, expected):
    rows = rank(shop, role, metric)
    assert rows == [tuple(row) for row in expected]
    print(role, metric, rows[0][1], rows[0][2])


def test_month_boundaries_duplicate_names_and_ties(shop):
    # Two product IDs, one shared name, equal totals. Both boundary lines count.
    assert rank(shop, "delivery", "revenue", "Mumbai") == [
        (2, "Cable", 300), (5, "Cable", 300)]
    assert rank(shop, "home", "units", "Mumbai") == []


def test_empty_result(shop):
    assert rank(shop, "delivery", "units", "Chennai") == []


def test_fanout_control(shop):
    # This deliberately incorrect join demonstrates why a valid query can be wrong.
    inflated = shop.execute("""
        SELECT SUM(i.quantity * i.unit_price) FROM shop.order_items i
        JOIN shop.payments p ON p.order_id = i.order_id WHERE i.order_id = 1
    """).fetchone()[0]
    assert inflated == 24000
    assert rank(shop, "delivery", "revenue")[0][2] == 12000


def test_reader_settings(shop):
    assert shop.execute("SELECT current_user, current_database()").fetchone() == (
        "shop_reader", "synthetic_shop")
    assert shop.execute("SHOW transaction_read_only").fetchone() == ("on",)
    assert shop.execute("SHOW statement_timeout").fetchone() == ("5s",)
    assert shop.execute("SHOW lock_timeout").fetchone() == ("1s",)
    assert not shop.execute("SELECT EXISTS (SELECT FROM pg_extension WHERE extname='vector')").fetchone()[0]
    assert shop.execute("SELECT count(*) FROM shop.orders").fetchone() == (9,)


@pytest.mark.parametrize("statement", [
    "UPDATE shop.orders SET status='cancelled' WHERE false",
    "DELETE FROM shop.order_items WHERE false",
    "INSERT INTO shop.customers SELECT 10, 'Test' WHERE false",
    "CREATE TABLE shop.forbidden (id integer)",
    "CREATE TEMP TABLE forbidden (id integer)",
])
def test_grants_deny_writes_even_in_read_write_transaction(shop, statement):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with shop.transaction(force_rollback=True):
            shop.execute("SET TRANSACTION READ WRITE")
            shop.execute(statement)


def test_app_separation_and_writable_schema():
    with connect("app", "text2sql_app", "app_user", "APP_USER_PASSWORD", 5432) as app:
        with app.transaction(force_rollback=True):
            assert app.execute("SELECT to_regnamespace('shop')").fetchone() == (None,)
            assert app.execute("SELECT vector_dims('[1,2]'::vector)").fetchone() == (2,)
            app.execute("CREATE TABLE app.probe (id integer PRIMARY KEY)")
            app.execute("INSERT INTO app.probe VALUES (1)")
            assert app.execute("SELECT id FROM app.probe").fetchone() == (1,)
