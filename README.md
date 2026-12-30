# AskQL

AskQL is a conversational text-to-SQL project for PostgreSQL. The first milestone is to answer questions about a synthetic shop, clarify ambiguous metrics or locations, and show how the result was calculated.

**Status** — Initial project setup. The API, database fixtures and chat interface are still pending.

## Development environment

Run these commands from the project root with uv installed.

```bash
uv sync --project backend --python 3.12 --locked
source backend/.venv/bin/activate
python -c "import fastapi, sqlalchemy, psycopg, sqlglot"
```

The backend uses a project-local Python environment. Run `deactivate` to leave it. For a single command without activation, use `uv run --project backend --locked python --version`.

Install the frontend dependencies with Node.js and npm available in your shell.

```bash
npm --prefix web ci
```

The planned local setup runs FastAPI and React on the host and two PostgreSQL databases in Docker Compose. One database holds application state. The assistant will access the shop database through a read-only account.
