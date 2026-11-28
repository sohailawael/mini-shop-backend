import os
import psycopg


def get_connection():
    dsn = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:toto123@127.0.0.1:1024/mini_shop",
    )
    return psycopg.connect(dsn)