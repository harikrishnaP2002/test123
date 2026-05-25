"""
Create all model tables on Turso cloud.

Usage (pick one):
  python migrate_to_turso.py --token YOUR_TURSO_TOKEN
  python setup_turso.py
  Put TURSO_AUTH_TOKEN in .env then: python migrate_to_turso.py

Manual (no Python token): open turso_schema.sql in Turso dashboard SQL console.
"""
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv, set_key

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"
SCHEMA_PATH = ROOT / "turso_schema.sql"

TABLES = [
    "shop_master",
    "product_master",
    "shop_product_link",
    "shop_product_price_link",
    "log_master",
]


def _save_token_to_env(token: str) -> None:
    if not ENV_PATH.exists():
        ENV_PATH.write_text(
            "TURSO_DATABASE_URL=libsql://kavinagency-harikrishnap2002.aws-ap-south-1.turso.io\n"
            f"TURSO_AUTH_TOKEN={token}\n",
            encoding="utf-8",
        )
    else:
        set_key(str(ENV_PATH), "TURSO_AUTH_TOKEN", token)


def _migrate_with_libsql(url: str, token: str) -> list[str]:
    import libsql

    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = libsql.connect(database=url, auth_token=token, _check_same_thread=False)
    conn.executescript(sql)
    conn.commit()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return [r[0] for r in rows]


def _migrate_with_sqlalchemy() -> list[str]:
    from sqlalchemy import text

    from website import create_app, db
    from website.models import (  # noqa: F401 - register models
        LogMaster,
        ProductMaster,
        ShopMaster,
        ShopProductLink,
        ShopProductPriceLink,
    )

    app = create_app()
    with app.app_context():
        db.create_all()
        rows = db.session.execute(
            text(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ).fetchall()
    return [r[0] for r in rows]


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate Flask models to Turso")
    parser.add_argument(
        "--token",
        help="Turso auth token (from turso.tech -> database -> Tokens)",
    )
    args = parser.parse_args()

    load_dotenv(ENV_PATH)

    url = os.getenv(
        "TURSO_DATABASE_URL",
        "libsql://kavinagency-harikrishnap2002.aws-ap-south-1.turso.io",
    ).strip()
    token = (args.token or os.getenv("TURSO_AUTH_TOKEN", "")).strip().strip("'\"")

    if not token or token == "your_turso_auth_token_here":
        print("ERROR: No Turso auth token.")
        print("\nOption A - command line:")
        print("  python migrate_to_turso.py --token eyJhbGciOi...")
        print("\nOption B - .env file:")
        print("  TURSO_AUTH_TOKEN=eyJhbGciOi...")
        print("  python migrate_to_turso.py")
        print("\nOption C - Turso website SQL console:")
        print("  Open turso_schema.sql, copy SQL, run in Turso dashboard")
        return 1

    _save_token_to_env(token)
    load_dotenv(ENV_PATH, override=True)

    print(f"Database: {url}")
    print("Creating tables on Turso...\n")

    try:
        found = _migrate_with_libsql(url, token)
        print("Method: libsql (direct SQL)")
    except Exception as exc:
        print(f"libsql direct failed ({exc}), trying SQLAlchemy...")
        os.environ["TURSO_AUTH_TOKEN"] = token
        found = _migrate_with_sqlalchemy()
        print("Method: SQLAlchemy db.create_all()")

    print("\nTables on Turso:")
    ok = True
    for name in TABLES:
        status = "OK" if name in found else "MISSING"
        if status == "MISSING":
            ok = False
        print(f"  [{status}] {name}")

    if ok:
        print("\nMigration complete. Run: python main.py")
        print("Should show: [DB] Using Turso (cloud)")
        return 0

    print("\nSome tables missing. Check errors above or run turso_schema.sql in Turso console.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
