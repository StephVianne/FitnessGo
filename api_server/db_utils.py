from datetime import date, datetime
from decimal import Decimal
import base64

from my_connector import auth_tbl


def clean_value(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, bytes):
        return base64.b64encode(value).decode("utf-8")

    return value


def clean_row(row):
    if row is None:
        return None

    return {
        key: clean_value(value)
        for key, value in row.items()
    }


def reset_connection_if_needed():
    try:
        if auth_tbl.db is None or not auth_tbl.db.is_connected():
            auth_tbl.db.reconnect(attempts=3, delay=1)
    except Exception:
        pass


def fetch_one(sql: str, params: tuple = ()):
    reset_connection_if_needed()

    cursor = None
    try:
        cursor = auth_tbl.db.cursor(dictionary=True, buffered=True)
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return clean_row(row)

    finally:
        if cursor:
            cursor.close()


def fetch_all(sql: str, params: tuple = ()):
    reset_connection_if_needed()

    cursor = None
    try:
        cursor = auth_tbl.db.cursor(dictionary=True, buffered=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [clean_row(row) for row in rows]

    finally:
        if cursor:
            cursor.close()


def execute_query(sql: str, params: tuple = ()):
    reset_connection_if_needed()

    cursor = None
    try:
        cursor = auth_tbl.db.cursor(buffered=True)
        cursor.execute(sql, params)
        auth_tbl.db.commit()

        return {
            "success": True,
            "lastrowid": cursor.lastrowid,
            "rowcount": cursor.rowcount
        }

    except Exception as e:
        auth_tbl.db.rollback()
        return {
            "success": False,
            "error": str(e)
        }

    finally:
        if cursor:
            cursor.close()