from __future__ import annotations

import mimetypes
import shutil
import uuid
from pathlib import Path
from typing import Iterable, Optional

from app.config import EXTENSION_CATEGORY_MAP, RETENTION_DAYS, VAULT_DIR
from app.data.repository import Repository
from app.models import FileRecord


class StorageService:
    def __init__(self, repo: Repository, vault_dir: Path = VAULT_DIR) -> None:
        self.repo = repo
        self.vault_dir = Path(vault_dir)

    @staticmethod
    def categorize(extension: str) -> str:
        return EXTENSION_CATEGORY_MAP.get(extension.lower(), "other")

    def ingest_file(
        self, user_id: int, source_path: str | Path, folder_id: Optional[int] = None
    ) -> FileRecord:
        src = Path(source_path)
        if not src.is_file():
            raise FileNotFoundError(src)
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        stored = self.vault_dir / f"{uuid.uuid4().hex}{src.suffix.lower()}"
        shutil.copy2(src, stored)
        mime_type = mimetypes.guess_type(src.name)[0] or "application/octet-stream"
        try:
            return self.repo.create_file(
                user_id=user_id,
                name=src.name,
                storage_path=str(stored),
                extension=src.suffix.lower(),
                mime_type=mime_type,
                category=self.categorize(src.suffix),
                size_bytes=stored.stat().st_size,
                folder_id=folder_id,
            )
        except Exception:
            stored.unlink(missing_ok=True)
            raise

    @staticmethod
    def delete_physical_files(paths: Iterable[str]) -> int:
        removed = 0
        for raw_path in paths:
            path = Path(raw_path)
            try:
                path.unlink(missing_ok=True)
                removed += 1
            except OSError:
                continue
        return removed

    def delete_file_permanently(self, file_id: int) -> None:
        path = self.repo.delete_file_permanently(file_id)
        if path:
            self.delete_physical_files([path])

    def delete_folder_permanently(self, folder_id: int) -> None:
        self.delete_physical_files(self.repo.delete_folder_permanently(folder_id))

    def run_startup_purge(self, retention_days: int = RETENTION_DAYS) -> int:
        return self.delete_physical_files(self.repo.purge_expired(retention_days=retention_days))
