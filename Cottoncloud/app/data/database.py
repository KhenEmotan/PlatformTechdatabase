from __future__ import annotations

import sqlite3
from pathlib import Path

from app.config import DB_PATH

SCHEMA_SQL = """
-- TODO: Add CREATE TABLE statements for users, folders, files, and indexes
"""


class Database:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        """Open a SQLite connection with row_factory and foreign keys enabled."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize(self) -> None:
        """Execute schema DDL and bootstrap the default user record."""
        # TODO: Run SCHEMA_SQL and insert default user if missing
        pass