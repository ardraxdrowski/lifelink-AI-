"""Dialect-aware column types for local SQLite vs production PostgreSQL."""

from sqlalchemy import JSON, String
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

from config import settings


def _use_sqlite_types() -> bool:
    return (settings.DATABASE_URL or "").lower().startswith("sqlite")


if _use_sqlite_types():
    JsonColumn = JSON
    StringArrayColumn = JSON  # list[str] stored as JSON array
else:
    JsonColumn = JSONB
    StringArrayColumn = ARRAY(String)
