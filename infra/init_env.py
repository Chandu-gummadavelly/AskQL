"""Generate local-only database credentials, preserving any existing file."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("APP_ADMIN_PASSWORD", "APP_USER_PASSWORD",
         "SHOP_ADMIN_PASSWORD", "SHOP_READER_PASSWORD")


def main():
    try:
        fd = os.open(ROOT / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print("Existing .env preserved.")
        return
    with os.fdopen(fd, "w") as output:
        for name in NAMES:
            output.write(f"{name}={secrets.token_hex(24)}\n")
    print("Created private .env for the local databases.")


if __name__ == "__main__":
    main()
