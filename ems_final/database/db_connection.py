"""
database/db_connection.py
─────────────────────────
PostgreSQL connectivity using psycopg2.
Replace Oracle oracledb entirely.
"""

import psycopg2
from psycopg2.extras import RealDictCursor

# ─── CHANGE THESE TO MATCH YOUR POSTGRESQL SETUP ──────────────
DB_HOST     = "localhost"
DB_PORT     = "5432"
DB_NAME     = "ems_db"          # your database name in pgAdmin
DB_USER     = "postgres"        # your PostgreSQL username
DB_PASSWORD = "nialqas@102"        # your PostgreSQL password
# ──────────────────────────────────────────────────────────────


def get_connection():
    """Return a fresh PostgreSQL connection."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        return conn
    except psycopg2.Error as e:
        raise ConnectionError(f"PostgreSQL connection failed: {e}") from e


def test_connection():
    """Quick connectivity check. Returns (True, None) or (False, error_str)."""
    try:
        conn = get_connection()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)
