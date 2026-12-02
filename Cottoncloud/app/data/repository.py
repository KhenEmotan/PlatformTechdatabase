from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Iterator, Optional

from app.config import DEFAULT_QUOTA_BYTES, DEFAULT_USERNAME, RETENTION_DAYS
from app.data.database import Database
from app.models import FileRecord, FolderRecord, UserSettings


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _folder(row: sqlite3.Row) -> FolderRecord:
    return FolderRecord(
        id=row["id"], user_id=row["user_id"], parent_id=row["parent_id"],
        name=row["name"], is_trashed=bool(row["is_trashed"]),
        deleted_at=row["deleted_at"], created_at=row["created_at"], updated_at=row["updated_at"],
    )


def _file(row: sqlite3.Row) -> FileRecord:
    return FileRecord(
        id=row["id"], user_id=row["user_id"], folder_id=row["folder_id"],
        name=row["name"], storage_path=row["storage_path"], extension=row["extension"],
        mime_type=row["mime_type"], category=row["category"], size_bytes=row["size_bytes"],
        is_starred=bool(row["is_starred"]), is_trashed=bool(row["is_trashed"]),
        deleted_at=row["deleted_at"], created_at=row["created_at"], updated_at=row["updated_at"],
        is_shared=bool(row["is_shared"]),
    )


class Repository:
    def __init__(self, db: Database) -> None:
        self.db = db

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = self.db.connect()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def get_default_user(self) -> UserSettings:
        with self._connection() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (DEFAULT_USERNAME,)).fetchone()
        if row is None:
            return UserSettings(1, DEFAULT_USERNAME, DEFAULT_QUOTA_BYTES, "dark", "grid", "")
        return UserSettings(
            row["id"], row["username"], row["storage_quota_bytes"], row["theme"],
            row["view_mode"], row["created_at"], row["startup_section"],
            bool(row["confirm_delete"]), bool(row["reduce_motion"]),
        )

    def update_theme(self, user_id: int, theme: str) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE users SET theme = ? WHERE id = ?", ("dark" if theme == "dark" else "light", user_id))

    def update_view_mode(self, user_id: int, view_mode: str) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE users SET view_mode = ? WHERE id = ?", ("list" if view_mode == "list" else "grid", user_id))

    def update_preferences(
        self, user_id: int, startup_section: str, confirm_delete: bool, reduce_motion: bool,
    ) -> None:
        section = "all" if startup_section == "all" else "home"
        with self._connection() as conn:
            conn.execute(
                "UPDATE users SET startup_section = ?, confirm_delete = ?, reduce_motion = ? WHERE id = ?",
                (section, int(confirm_delete), int(reduce_motion), user_id),
            )

    def get_storage_used(self, user_id: int) -> int:
        with self._connection() as conn:
            row = conn.execute("SELECT COALESCE(SUM(size_bytes), 0) FROM files WHERE user_id = ?", (user_id,)).fetchone()
        return int(row[0])

    def create_folder(self, user_id: int, name: str, parent_id: Optional[int] = None) -> FolderRecord:
        now = _now()
        with self._connection() as conn:
            cur = conn.execute(
                "INSERT INTO folders(user_id, parent_id, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, parent_id, name.strip(), now, now),
            )
            row = conn.execute("SELECT * FROM folders WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _folder(row)

    def get_folder(self, folder_id: int) -> Optional[FolderRecord]:
        with self._connection() as conn:
            row = conn.execute("SELECT * FROM folders WHERE id = ?", (folder_id,)).fetchone()
        return _folder(row) if row else None

    def list_folders(
        self, user_id: int, parent_id: Optional[int] = None, trashed: bool = False,
        search_query: str = "", all_folders: bool = False,
    ) -> list[FolderRecord]:
        sql = "SELECT * FROM folders WHERE user_id = ? AND is_trashed = ?"
        params: list[object] = [user_id, int(trashed)]
        if not all_folders:
            sql += " AND parent_id IS ?"
            params.append(parent_id)
        if search_query:
            sql += " AND name LIKE ?"
            params.append("%" + search_query + "%")
        sql += " ORDER BY name COLLATE NOCASE"
        with self._connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_folder(row) for row in rows]

    def rename_folder(self, folder_id: int, new_name: str) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE folders SET name = ?, updated_at = ? WHERE id = ?", (new_name.strip(), _now(), folder_id))

    def soft_delete_folder(self, folder_id: int) -> None:
        now = _now()
        with self._connection() as conn:
            conn.execute(
                """WITH RECURSIVE tree(id) AS (
                       SELECT id FROM folders WHERE id = ?
                       UNION ALL SELECT f.id FROM folders f JOIN tree t ON f.parent_id = t.id
                   )
                   UPDATE folders SET is_trashed = 1, deleted_at = COALESCE(deleted_at, ?)
                   WHERE id IN (SELECT id FROM tree)""", (folder_id, now),
            )
            conn.execute(
                """WITH RECURSIVE tree(id) AS (
                       SELECT id FROM folders WHERE id = ?
                       UNION ALL SELECT f.id FROM folders f JOIN tree t ON f.parent_id = t.id
                   )
                   UPDATE files SET is_trashed = 1, deleted_at = COALESCE(deleted_at, ?)
                   WHERE folder_id IN (SELECT id FROM tree)""", (folder_id, now),
            )

    def restore_folder(self, folder_id: int) -> None:
        with self._connection() as conn:
            conn.execute(
                """WITH RECURSIVE tree(id) AS (
                       SELECT id FROM folders WHERE id = ?
                       UNION ALL SELECT f.id FROM folders f JOIN tree t ON f.parent_id = t.id
                   )
                   UPDATE folders SET is_trashed = 0, deleted_at = NULL, updated_at = ?
                   WHERE id IN (SELECT id FROM tree)""", (folder_id, _now()),
            )
            conn.execute(
                """WITH RECURSIVE tree(id) AS (
                       SELECT id FROM folders WHERE id = ?
                       UNION ALL SELECT f.id FROM folders f JOIN tree t ON f.parent_id = t.id
                   )
                   UPDATE files SET is_trashed = 0, deleted_at = NULL, updated_at = ?
                   WHERE folder_id IN (SELECT id FROM tree)""", (folder_id, _now()),
            )

    def delete_folder_permanently(self, folder_id: int) -> list[str]:
        with self._connection() as conn:
            ids = conn.execute(
                """WITH RECURSIVE tree(id) AS (
                       SELECT id FROM folders WHERE id = ?
                       UNION ALL SELECT f.id FROM folders f JOIN tree t ON f.parent_id = t.id
                   ) SELECT id FROM tree""", (folder_id,),
            ).fetchall()
            folder_ids = [row["id"] for row in ids]
            if not folder_ids:
                return []
            marks = ",".join("?" for _ in folder_ids)
            paths = [row["storage_path"] for row in conn.execute(
                f"SELECT storage_path FROM files WHERE folder_id IN ({marks})", folder_ids
            ).fetchall()]
            conn.execute(f"DELETE FROM files WHERE folder_id IN ({marks})", folder_ids)
            conn.execute(f"DELETE FROM folders WHERE id IN ({marks})", folder_ids)
        return paths

    def create_file(
        self, user_id: int, name: str, storage_path: str, extension: str,
        mime_type: str, category: str, size_bytes: int, folder_id: Optional[int] = None,
    ) -> FileRecord:
        now = _now()
        with self._connection() as conn:
            cur = conn.execute(
                """INSERT INTO files(user_id, folder_id, name, storage_path, extension, mime_type,
                   category, size_bytes, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (user_id, folder_id, name, storage_path, extension.lower(), mime_type, category, size_bytes, now, now),
            )
            row = conn.execute("SELECT * FROM files WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _file(row)

    def list_files(
        self, user_id: int, folder_id: Optional[int] = None, category: Optional[str] = None,
        starred_only: bool = False, trashed: bool = False, search_query: str = "",
        all_folders: bool = False, shared_only: bool = False, recent: bool = False,
    ) -> list[FileRecord]:
        sql = "SELECT * FROM files WHERE user_id = ? AND is_trashed = ?"
        params: list[object] = [user_id, int(trashed)]
        if not all_folders:
            sql += " AND folder_id IS ?"
            params.append(folder_id)
        if category:
            sql += " AND category = ?"
            params.append(category)
        if starred_only:
            sql += " AND is_starred = 1"
        if shared_only:
            sql += " AND is_shared = 1"
        if search_query:
            sql += " AND name LIKE ?"
            params.append("%" + search_query + "%")
        sql += " ORDER BY " + ("updated_at DESC, name COLLATE NOCASE" if recent else "name COLLATE NOCASE")
        with self._connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_file(row) for row in rows]

    def rename_file(self, file_id: int, new_name: str) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE files SET name = ?, updated_at = ? WHERE id = ?", (new_name.strip(), _now(), file_id))

    def toggle_star(self, file_id: int) -> bool:
        with self._connection() as conn:
            conn.execute("UPDATE files SET is_starred = 1 - is_starred, updated_at = ? WHERE id = ?", (_now(), file_id))
            row = conn.execute("SELECT is_starred FROM files WHERE id = ?", (file_id,)).fetchone()
        return bool(row["is_starred"]) if row else False

    def toggle_share(self, file_id: int) -> bool:
        with self._connection() as conn:
            conn.execute("UPDATE files SET is_shared = 1 - is_shared, updated_at = ? WHERE id = ?", (_now(), file_id))
            row = conn.execute("SELECT is_shared FROM files WHERE id = ?", (file_id,)).fetchone()
        return bool(row["is_shared"]) if row else False

    def soft_delete_file(self, file_id: int) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE files SET is_trashed = 1, deleted_at = ?, updated_at = ? WHERE id = ?", (_now(), _now(), file_id))

    def restore_file(self, file_id: int) -> None:
        with self._connection() as conn:
            conn.execute("UPDATE files SET is_trashed = 0, deleted_at = NULL, updated_at = ? WHERE id = ?", (_now(), file_id))

    def delete_file_permanently(self, file_id: int) -> Optional[str]:
        with self._connection() as conn:
            row = conn.execute("SELECT storage_path FROM files WHERE id = ?", (file_id,)).fetchone()
            if row:
                conn.execute("DELETE FROM files WHERE id = ?", (file_id,))
                return str(row["storage_path"])
        return None

    def purge_expired(self, retention_days: int = RETENTION_DAYS) -> list[str]:
        cutoff = (datetime.now() - timedelta(days=retention_days)).strftime("%Y-%m-%d %H:%M:%S")
        with self._connection() as conn:
            folder_ids = [row["id"] for row in conn.execute(
                "SELECT id FROM folders WHERE is_trashed = 1 AND deleted_at <= ? ORDER BY id", (cutoff,)
            ).fetchall()]
        paths: list[str] = []
        for folder_id in folder_ids:
            paths.extend(self.delete_folder_permanently(folder_id))
        with self._connection() as conn:
            rows = conn.execute(
                "SELECT id, storage_path FROM files WHERE is_trashed = 1 AND deleted_at <= ?", (cutoff,)
            ).fetchall()
            paths.extend(row["storage_path"] for row in rows)
            conn.executemany("DELETE FROM files WHERE id = ?", [(row["id"],) for row in rows])
        return list(dict.fromkeys(paths))
