from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from app.config import DB_PATH, DEFAULT_QUOTA_BYTES, DEFAULT_USERNAME


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    storage_quota_bytes INTEGER NOT NULL,
    theme TEXT NOT NULL DEFAULT 'dark' CHECK (theme IN ('light', 'dark')),
    view_mode TEXT NOT NULL DEFAULT 'grid' CHECK (view_mode IN ('grid', 'list')),
    startup_section TEXT NOT NULL DEFAULT 'home' CHECK (startup_section IN ('home', 'all')),
    confirm_delete INTEGER NOT NULL DEFAULT 1 CHECK (confirm_delete IN (0, 1)),
    reduce_motion INTEGER NOT NULL DEFAULT 0 CHECK (reduce_motion IN (0, 1)),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS folders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    parent_id INTEGER REFERENCES folders(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    is_trashed INTEGER NOT NULL DEFAULT 0,
    deleted_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    folder_id INTEGER REFERENCES folders(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    storage_path TEXT NOT NULL UNIQUE,
    extension TEXT NOT NULL DEFAULT '',
    mime_type TEXT NOT NULL DEFAULT 'application/octet-stream',
    category TEXT NOT NULL DEFAULT 'other',
    size_bytes INTEGER NOT NULL DEFAULT 0,
    is_starred INTEGER NOT NULL DEFAULT 0,
    is_shared INTEGER NOT NULL DEFAULT 0,
    is_trashed INTEGER NOT NULL DEFAULT 0,
    deleted_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_folders_parent ON folders(user_id, parent_id, is_trashed);
CREATE INDEX IF NOT EXISTS idx_files_folder ON files(user_id, folder_id, is_trashed);
CREATE INDEX IF NOT EXISTS idx_files_updated ON files(user_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_files_category ON files(user_id, category);
"""


class Database:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self) -> None:
        conn = self.connect()
        try:
            conn.executescript(SCHEMA_SQL)
            file_columns = {row["name"] for row in conn.execute("PRAGMA table_info(files)")}
            if "is_shared" not in file_columns:
                conn.execute("ALTER TABLE files ADD COLUMN is_shared INTEGER NOT NULL DEFAULT 0")
            user_columns = {row["name"] for row in conn.execute("PRAGMA table_info(users)")}
            migrations = {
                "startup_section": "ALTER TABLE users ADD COLUMN startup_section TEXT NOT NULL DEFAULT 'home' CHECK (startup_section IN ('home', 'all'))",
                "confirm_delete": "ALTER TABLE users ADD COLUMN confirm_delete INTEGER NOT NULL DEFAULT 1 CHECK (confirm_delete IN (0, 1))",
                "reduce_motion": "ALTER TABLE users ADD COLUMN reduce_motion INTEGER NOT NULL DEFAULT 0 CHECK (reduce_motion IN (0, 1))",
            }
            for column, statement in migrations.items():
                if column not in user_columns:
                    conn.execute(statement)
            conn.execute(
                """INSERT OR IGNORE INTO users
                   (username, storage_quota_bytes, theme, view_mode, created_at)
                   VALUES (?, ?, 'dark', 'grid', ?)""",
                (DEFAULT_USERNAME, DEFAULT_QUOTA_BYTES, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()
        finally:
            conn.close()
