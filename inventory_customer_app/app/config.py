from __future__ import annotations

import os
from pathlib import Path

APP_NAME: str = "Inventory & Customer Management System"
BASE_DIR: Path = Path(__file__).resolve().parents[1]
DATA_DIR: Path = BASE_DIR / "data"
DB_FILENAME: str = "app.db"
DEFAULT_DB_PATH: Path = DATA_DIR / DB_FILENAME

DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def get_db_path() -> Path:
    override = os.getenv("APP_DB_PATH")
    if override:
        return Path(override)
    return DEFAULT_DB_PATH
