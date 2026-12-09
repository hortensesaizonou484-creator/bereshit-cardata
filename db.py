import sqlite3
import pandas as pd
from config import DB_PATH


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def save(df: pd.DataFrame, table: str, replace: bool = False) -> int:
    with _conn() as conn:
        df.to_sql(table, conn, index=False, if_exists="replace" if replace else "append")
        # keep the table free of exact duplicates after appending
        full = pd.read_sql(f"SELECT * FROM {table}", conn).drop_duplicates()
        full.to_sql(table, conn, index=False, if_exists="replace")
        return len(full)


def load(table: str) -> pd.DataFrame:
    with _conn() as conn:
        try:
            return pd.read_sql(f"SELECT * FROM {table}", conn)
        except Exception:
            return pd.DataFrame()
