from __future__ import annotations

from pathlib import Path
import pytest


@pytest.mark.skip(reason="Implement Database, Repository, and StorageService first")
def test_recent_trashed_file_survives_purge(tmp_path: Path) -> None:
    """Items deleted less than 30 days ago stay in Recycle Bin and can be restored."""
    # TODO: Soft-delete file, backdate deleted_at by 10 days, run purge, assert preserved
    raise NotImplementedError


@pytest.mark.skip(reason="Implement Database, Repository, and StorageService first")
def test_expired_trashed_file_is_purged(tmp_path: Path) -> None:
    """Items deleted more than 30 days ago are removed from SQLite and local disk."""
    # TODO: Soft-delete file, backdate deleted_at by 31 days, run purge, assert removed
    raise NotImplementedError


@pytest.mark.skip(reason="Implement Database, Repository, and StorageService first")
def test_expired_trashed_folder_cascades_disk_cleanup(tmp_path: Path) -> None:
    """Purging an expired folder deletes nested subfolders and unlinks child files."""
    # TODO: Create nested folder + file, backdate folder by 35 days, run purge, assert cleanup
    raise NotImplementedError