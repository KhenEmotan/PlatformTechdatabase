from __future__ import annotations

from typing import Optional

from app.config import DEFAULT_QUOTA_BYTES, DEFAULT_USERNAME, RETENTION_DAYS
from app.data.database import Database
from app.models import FileRecord, FolderRecord, UserSettings


class Repository:
    def __init__(self, db: Database) -> None:
        self.db = db

    # --- User & Preferences ---
    def get_default_user(self) -> UserSettings:
        # TODO: Query users table for DEFAULT_USERNAME
        return UserSettings(
            id=1,
            username=DEFAULT_USERNAME,
            storage_quota_bytes=DEFAULT_QUOTA_BYTES,
            theme="light",
            view_mode="grid",
            created_at="",
        )

    def update_theme(self, user_id: int, theme: str) -> None:
        # TODO: Persist theme in users table
        pass

    def update_view_mode(self, user_id: int, view_mode: str) -> None:
        # TODO: Persist view_mode in users table
        pass

    def get_storage_used(self, user_id: int) -> int:
        # TODO: Return SUM(size_bytes) from files table
        return 0

    # --- Folders ---
    def create_folder(
        self, user_id: int, name: str, parent_id: Optional[int] = None
    ) -> FolderRecord:
        # TODO: Insert folder row and return FolderRecord
        return FolderRecord(
            id=0,
            user_id=user_id,
            parent_id=parent_id,
            name=name,
            is_trashed=False,
            deleted_at=None,
            created_at="",
            updated_at="",
        )

    def list_folders(
        self,
        user_id: int,
        parent_id: Optional[int] = None,
        trashed: bool = False,
        search_query: str = "",
    ) -> list[FolderRecord]:
        # TODO: Query folders matching filters
        return []

    def rename_folder(self, folder_id: int, new_name: str) -> None:
        # TODO: Update folder name in SQLite
        pass

    def soft_delete_folder(self, folder_id: int) -> None:
        # TODO: Mark folder tree and nested files as trashed
        pass

    def restore_folder(self, folder_id: int) -> None:
        # TODO: Restore folder tree and nested files
        pass

    def delete_folder_permanently(self, folder_id: int) -> list[str]:
        # TODO: Delete folder tree from DB and return affected file paths
        return []

    # --- Files ---
    def create_file(
        self,
        user_id: int,
        name: str,
        storage_path: str,
        extension: str,
        mime_type: str,
        category: str,
        size_bytes: int,
        folder_id: Optional[int] = None,
    ) -> FileRecord:
        # TODO: Insert file row and return FileRecord
        return FileRecord(
            id=0,
            user_id=user_id,
            folder_id=folder_id,
            name=name,
            storage_path=storage_path,
            extension=extension,
            mime_type=mime_type,
            category=category,
            size_bytes=size_bytes,
            is_starred=False,
            is_trashed=False,
            deleted_at=None,
            created_at="",
            updated_at="",
        )

    def list_files(
        self,
        user_id: int,
        folder_id: Optional[int] = None,
        category: Optional[str] = None,
        starred_only: bool = False,
        trashed: bool = False,
        search_query: str = "",
    ) -> list[FileRecord]:
        # TODO: Query files matching filters
        return []

    def rename_file(self, file_id: int, new_name: str) -> None:
        # TODO: Update file name in SQLite
        pass

    def toggle_star(self, file_id: int) -> bool:
        # TODO: Flip is_starred in SQLite and return new state
        return False

    def soft_delete_file(self, file_id: int) -> None:
        # TODO: Mark file as trashed with deleted_at timestamp
        pass

    def restore_file(self, file_id: int) -> None:
        # TODO: Clear is_trashed and deleted_at
        pass

    def delete_file_permanently(self, file_id: int) -> Optional[str]:
        # TODO: Delete file row and return its storage_path
        return None

    # --- Recycle Bin Auto-Purge ---
    def purge_expired(self, retention_days: int = RETENTION_DAYS) -> list[str]:
        # TODO: Delete trashed rows older than retention_days and return file paths
        return []