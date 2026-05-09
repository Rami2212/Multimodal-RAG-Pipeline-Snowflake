from __future__ import annotations


def escape_sql_string(value: str) -> str:
    return value.replace("'", "''")


def get_schema_name(session) -> str:
    current_user = session.get_current_user()
    return current_user.strip('"').lower()
