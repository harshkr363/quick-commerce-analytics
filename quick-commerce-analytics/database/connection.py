"""
Database connection layer.

Tries to connect to a live MySQL database first (set your credentials via
environment variables below). If that connection is unavailable -- which is
the case out of the box, since no MySQL server ships with this project -- it
falls back automatically to an in-memory SQLite database seeded with
realistic sample data (see utils/mock_data.py). Every query in utils/queries.py
runs unchanged against either backend.
"""

import os
import streamlit as st
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
import pandas as pd

from utils.mock_data import get_sqlite_engine

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", ""))
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "quick_commerce_db")


@st.cache_resource(show_spinner=False)
def _get_engine():
    """Returns (engine, using_mock_data: bool)."""
    try:
        mysql_engine = create_engine(
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
            pool_pre_ping=True,
            connect_args={"connect_timeout": 2},
        )
        with mysql_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return mysql_engine, False
    except Exception:
        return get_sqlite_engine(), True


def run_query(query: str) -> pd.DataFrame:
    engine, _ = _get_engine()
    return pd.read_sql(query, engine)


def using_mock_data() -> bool:
    _, mock = _get_engine()
    return mock
