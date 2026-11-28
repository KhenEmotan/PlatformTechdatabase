from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

from app.config import RETENTION_DAYS, VAULT_DIR
from app.data.repository import Repository
from app.models import FileRecord


class StorageService:
    def __init__(self, repo: Repository, vault_dir: Path = VAULT_DIR) -> None:
        self.repo = repo
        self.vault_dir = Path(vault_dir)

    @staticmethod
    def categorize(extension: str) -> str:
        # TODO: Look up extension in EXTENSION_CATEGORY_MAP
        return "other"

    def ingest_file(
        self,
        user_id: int,
        source_path: str | Path,
        folder_id: Optional[int] = None,
    ) -> FileRecord:
        # TODO: Copy file into vault_dir, detect metadata, and save via repo
        src = Path(source_path)
        return self.repo.create_file(
            user_id=user_id,
            name=src.name,
            storage_path=str(src),
            extension=src.suffix.lower(),
            mime_type="application/octet-stream",
            category=self.categorize(src.suffix),
            size_bytes=0,
            folder_id=folder_id,
        )

    @staticmethod
    def delete_physical_files(paths: Iterable[str]) -> int:
        # TODO: Unlink existing files on disk and return count removed
        return 0

    def delete_file_permanently(self, file_id: int) -> None:
        # TODO: Remove DB row via repo and unlink physical file
        pass

    def delete_folder_permanently(self, folder_id: int) -> None:
        # TODO: Remove folder tree via repo and unlink child files
        pass

    def run_startup_purge(self, retention_days: int = RETENTION_DAYS) -> int:
        expired_paths = self.repo.purge_expired(retention_days=retention_days)
        return self.delete_physical_files(expired_paths)