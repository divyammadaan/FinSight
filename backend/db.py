# db.py
# -----------------------------------------------
# One place for the database connection.
# Reads settings from environment variables so the same code runs
# locally (defaults below) and on a host (values set there).
# -----------------------------------------------
import os
from mysql.connector import connect


def get_conn():
    return connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "1234"),
        database=os.getenv("DB_NAME", "FinSight"),
    )
