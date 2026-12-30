# AskQL

AskQL is a conversational text-to-SQL project for PostgreSQL. Its first question is “What was our top product in Hyderabad in November 2025?” Revenue and units produce different rankings. The city can refer to a delivery or to a customer’s home.

**Phase 0** establishes reference answers, access boundaries and a reproducible database environment. Chat, model integration and query generation come later. No model credentials or external datasets are required.

## Local setup

Run from the repository root on Linux. Install uv, Node.js 24.19.0 (or nvm) and Docker Engine with Compose v2. The backend stays in its own Python environment.

```bash
uv sync --project backend --locked --python 3.12
source backend/.venv/bin/activate
nvm use  # if using nvm
npm --prefix web ci
python infra/init_env.py
docker compose config --quiet
docker compose up -d --wait
python -m pytest backend/tests -q -s
```

The credential generator creates a private local `.env` once. The Compose services bind only to loopback. Use the following non-admin identities for local SQL clients.

| Database | Port | Login | Password key in .env |
|---|---:|---|---|
| text2sql_app | 5432 | app_user | APP_USER_PASSWORD |
| synthetic_shop | 5433 | shop_reader | SHOP_READER_PASSWORD |

The app role can write in the app schema. Only the app database contains pgvector. The shop role can read five fixture tables. Bootstrap scripts run **only on the first start of empty volumes**. Editing a password in the file will not update an existing role.

To verify persistence, restart the services and rerun the same tests. Use `docker compose down` to stop services while retaining data volumes.

```bash
docker compose restart
docker compose up -d --wait
python -m pytest backend/tests -q -s
```

### Test without Docker

With the virtual environment active, run `python infra/test_local.py` as a non-root user on Linux. This runs the same SQL scripts and tests using two temporary PostgreSQL 16 clusters from the development dependency pgserver. The runner uses private Unix sockets, checks results before and after restart, then cleans up. This exercises PostgreSQL and does not test Docker networking or volumes.

## Reference results

The four completed orders in [orders.sql](fixtures/synthetic/orders.sql) are the starting point. [Additional cases](fixtures/synthetic/edges.sql) cover dates, cancellation, split payments, a refund, duplicate product names and ties.

| Meaning of Hyderabad | Gross item revenue | Units sold |
|---|---|---|
| Delivery city | Monitor · ₹12,000 | Cable · 20 |
| Customer home city | Headphones · ₹6,000 | Charger · 8 |

The [independent SQL](evals/reference.sql) checks completed orders placed in November 2025 in Asia/Kolkata. Gross item revenue is quantity times unit price before refunds. Each order line counts once. Ranking breaks ties by ascending product ID. The [hand-checked results](evals/expected.json) include both products for each interpretation.

The tests only target these local synthetic databases. Do not use customer data or production credentials.
