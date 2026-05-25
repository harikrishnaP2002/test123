"""
Configure Turso and migrate tables.
Run: python setup_turso.py
      python setup_turso.py --token eyJhbGciOi...
"""
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv, set_key

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"
EXAMPLE_PATH = ROOT / ".env.example"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", help="Turso auth token")
    args = parser.parse_args()

    if not ENV_PATH.exists():
        if EXAMPLE_PATH.exists():
            ENV_PATH.write_text(EXAMPLE_PATH.read_text(encoding="utf-8"), encoding="utf-8")
            print(f"Created {ENV_PATH}")
        else:
            ENV_PATH.write_text(
                "TURSO_DATABASE_URL=libsql://kavinagency-harikrishnap2002.aws-ap-south-1.turso.io\n"
                "TURSO_AUTH_TOKEN=\n",
                encoding="utf-8",
            )
            print(f"Created {ENV_PATH}")

    load_dotenv(ENV_PATH)
    token = (args.token or os.getenv("TURSO_AUTH_TOKEN", "")).strip().strip("'\"")
    if not token or token == "your_turso_auth_token_here":
        print("\nPaste your Turso database auth token (from https://turso.tech -> your DB -> Tokens):")
        new_token = input("TURSO_AUTH_TOKEN: ").strip()
        if not new_token:
            print("No token entered. Run: python migrate_to_turso.py --token YOUR_TOKEN")
            return 1
        set_key(str(ENV_PATH), "TURSO_AUTH_TOKEN", new_token)
        load_dotenv(ENV_PATH, override=True)
        token = new_token
    elif args.token:
        set_key(str(ENV_PATH), "TURSO_AUTH_TOKEN", token)
        load_dotenv(ENV_PATH, override=True)

    import migrate_to_turso

    sys.argv = ["migrate_to_turso.py", "--token", token]
    return migrate_to_turso.main()


if __name__ == "__main__":
    raise SystemExit(main())
