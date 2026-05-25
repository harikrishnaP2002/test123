"""Turso cloud database (libSQL over HTTPS). Required on Render / production."""

import os

import libsql
from sqlalchemy.pool import NullPool

DEFAULT_TURSO_URL = "libsql://kavinagency-harikrishnap2002.aws-ap-south-1.turso.io"
_PLACEHOLDER_TOKENS = frozenset({
    "",
    "your_turso_auth_token_here",
    "eyJfake.token.here",
})


def _clean_token(token: str) -> str:
    return token.strip().strip("'\"")


def is_cloud_host() -> bool:
    """True when running on Render or other cloud (no local disk DB)."""
    return (
        os.getenv("RENDER") == "true"
        or os.getenv("RENDER_EXTERNAL_HOSTNAME")
        or os.getenv("FORCE_TURSO") == "1"
    )


def get_turso_config() -> tuple[str, str]:
    url = os.getenv("TURSO_DATABASE_URL", DEFAULT_TURSO_URL).strip()
    token = _clean_token(os.getenv("TURSO_AUTH_TOKEN", ""))
    return url, token


def use_turso() -> bool:
    """Cloud always uses Turso; local dev can use SQLite only if token is missing."""
    _, token = get_turso_config()
    if token in _PLACEHOLDER_TOKENS:
        return False
    return token.startswith("eyJ") and len(token) > 40


def require_turso_config() -> None:
    if use_turso():
        return
    if is_cloud_host():
        raise RuntimeError(
            "Render requires Turso. Set environment variables in Render dashboard:\n"
            "  TURSO_DATABASE_URL=libsql://kavinagency-harikrishnap2002.aws-ap-south-1.turso.io\n"
            "  TURSO_AUTH_TOKEN=<token from turso.tech -> Tokens>\n"
            "Then run: python migrate_to_turso.py --token YOUR_TOKEN"
        )
    raise RuntimeError(
        "Set TURSO_AUTH_TOKEN in .env for Turso, or use local dev without cloud env vars."
    )


class _TursoConnectionAdapter:
    """Adapts libsql remote connections for SQLAlchemy's SQLite dialect."""

    def __init__(self, conn):
        self._conn = conn

    def create_function(self, *args, **kwargs):
        return None

    def __getattr__(self, name):
        return getattr(self._conn, name)


def turso_connect():
    """Open remote libSQL connection to Turso (HTTPS API under the hood)."""
    require_turso_config()
    url, token = get_turso_config()
    conn = libsql.connect(
        database=url,
        auth_token=token,
        _check_same_thread=False,
    )
    return _TursoConnectionAdapter(conn)


def test_turso_connection() -> tuple[bool, str]:
    try:
        conn = turso_connect()
        conn.execute("SELECT 1")
        return True, "connected"
    except Exception as exc:
        return False, str(exc)


def get_database_uri(base_dir: str) -> str:
    if use_turso() or is_cloud_host():
        return "sqlite:///"
    return "sqlite:///" + os.path.join(base_dir, "database.db")


def get_engine_options() -> dict:
    if use_turso() or is_cloud_host():
        return {
            "creator": turso_connect,
            "poolclass": NullPool,
            "connect_args": {"check_same_thread": False},
        }
    return {
        "pool_size": 10,
        "max_overflow": 20,
        "pool_pre_ping": True,
        "connect_args": {
            "timeout": 30,
            "check_same_thread": False,
        },
    }


def get_db_mode_label() -> str:
    if use_turso():
        return "Turso (cloud API)"
    if is_cloud_host():
        return "Turso (REQUIRED - token missing)"
    return "SQLite (local database.db)"
