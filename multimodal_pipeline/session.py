from __future__ import annotations

from typing import Tuple
from .config import Settings


def _require_snowflake():
    try:
        from snowflake.snowpark import Session  # type: ignore
        from snowflake.core import Root  # type: ignore
    except ImportError as exc:  # pragma: no cover - dependency guarded
        raise RuntimeError(
            "Snowflake dependencies are not installed. Install requirements.txt first."
        ) from exc
    return Session, Root


def create_session(settings: Settings):
    Session, _ = _require_snowflake()
    return Session.builder.configs(
        {
            "account": settings.account,
            "user": settings.user,
            "authenticator": "programmatic_access_token",
            "token": settings.pat,
            "role": settings.role,
            "warehouse": settings.warehouse,
            "database": settings.database,
        }
    ).create()


def create_session_and_root(settings: Settings) -> Tuple[object, object]:
    Session, Root = _require_snowflake()
    session = Session.builder.configs(
        {
            "account": settings.account,
            "user": settings.user,
            "authenticator": "programmatic_access_token",
            "token": settings.pat,
            "role": settings.role,
            "warehouse": settings.warehouse,
            "database": settings.database,
        }
    ).create()
    return session, Root(session)
