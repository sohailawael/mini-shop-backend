import os
import psycopg


def get_connection():
    if os.getenv("SKIP_DB", "1") == "1":
        raise ConnectionError("Database connection skipped for fast response")
    dsn = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:toto123@127.0.0.1:1024/mini_shop",
    )
    return psycopg.connect(dsn, connect_timeout=1)