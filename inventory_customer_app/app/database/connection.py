from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator
from pathlib import Path

from app.config import get_db_path


def _ensure_db_dir(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    db_path = get_db_path()
    _ensure_db_dir(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:  # pylint: disable=broad-except
        conn.rollback()
        raise
    finally:
        conn.close()
