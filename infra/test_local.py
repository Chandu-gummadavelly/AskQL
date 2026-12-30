"""Exercise the Compose bootstrap SQL on two disposable PostgreSQL clusters."""
import os
import secrets
import subprocess
import sys
from contextlib import ExitStack
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from init_env import NAMES, ROOT

BIN = Path(find_spec("pgserver").origin).parent / "pginstall/bin"


def run(tool, *args, env=None):
    subprocess.run([BIN / tool, *args], check=True, cwd=ROOT, env=env)


def prepare(stack, folder, service, database, scripts, credentials):
    data = folder / "data"
    folder.mkdir(mode=0o700)
    admin = service + "_admin"
    password = credentials[service.upper() + "_ADMIN_PASSWORD"]
    pwfile = folder / "password"
    pwfile.write_text(password)
    run("initdb", "-D", data, "-U", admin, "--no-locale", "-E", "UTF8",
        "-A", "scram-sha-256", "--pwfile", pwfile, "--no-instructions")
    pwfile.unlink()
    # Private Unix socket only. No TCP listeners or system PostgreSQL changes.
    run("pg_ctl", "-D", data, "-l", folder / "postgres.log",
        "-o", f"-k {folder} -c listen_addresses= -p 5432", "-w", "start")
    stack.callback(run, "pg_ctl", "-D", data, "-m", "fast", "-w", "stop")
    env = dict(os.environ, **credentials, PGPASSWORD=password)
    connection = ["-h", folder, "-p", "5432", "-U", admin]
    run("createdb", *connection, database, env=env)
    for script in scripts:
        run("psql", *connection, "-X", "-q", "-v", "ON_ERROR_STOP=1",
            "-d", database, "-f", script, env=env)
    return data


def main():
    credentials = {key: secrets.token_hex(24) for key in NAMES}
    with TemporaryDirectory(prefix="askql-", dir="/tmp") as tmp, ExitStack() as stack:
        root = Path(tmp)
        app = prepare(stack, root / "app", "app", "text2sql_app",
                      ["infra/vector.sql", "infra/app.sql"], credentials)
        shop = prepare(stack, root / "shop", "shop", "synthetic_shop", [
            "fixtures/synthetic/schema.sql", "fixtures/synthetic/orders.sql",
            "fixtures/synthetic/edges.sql", "infra/reader.sql"
        ], credentials)
        env = dict(os.environ, ASKQL_TEST_ROOT=tmp,
                   APP_USER_PASSWORD=credentials["APP_USER_PASSWORD"],
                   SHOP_READER_PASSWORD=credentials["SHOP_READER_PASSWORD"])
        for stage in ("fresh databases", "after restart"):
            print(f"Testing {stage}", flush=True)
            if stage == "after restart":
                for data in (app, shop):
                    run("pg_ctl", "-D", data, "-l", data.parent / "postgres.log",
                        "-m", "fast", "-w", "restart")
            subprocess.run([sys.executable, "-m", "pytest", "backend/tests", "-q", "-s"],
                           env=env, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
