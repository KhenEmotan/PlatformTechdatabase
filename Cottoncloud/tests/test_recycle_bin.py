from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from app.data.database import Database
from app.data.repository import Repository
from app.services.storage_service import StorageService


def _services(tmp_path: Path) -> tuple[Database, Repository, StorageService, int]:
    db = Database(tmp_path / "cottoncloud.db")
    db.initialize()
    repo = Repository(db)
    user = repo.get_default_user()
    storage = StorageService(repo, tmp_path / "vault")
    return db, repo, storage, user.id


def _backdate(db: Database, table: str, record_id: int, days: int) -> None:
    timestamp = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    conn = db.connect()
    try:
        conn.execute(
            f"UPDATE {table} SET deleted_at = ?, updated_at = ? WHERE id = ?",
            (timestamp, timestamp, record_id),
        )
        conn.commit()
    finally:
        conn.close()


def _source_file(tmp_path: Path, name: str = "notes.txt") -> Path:
    source = tmp_path / name
    source.write_text("CottonCloud test file", encoding="utf-8")
    return source


def test_recent_trashed_file_survives_purge(tmp_path: Path) -> None:
    """Files trashed fewer than 30 days ago remain available and can be restored."""
    db, repo, storage, user_id = _services(tmp_path)
    record = storage.ingest_file(user_id, _source_file(tmp_path))
    stored_path = Path(record.storage_path)

    repo.soft_delete_file(record.id)
    _backdate(db, "files", record.id, 10)

    storage.run_startup_purge(retention_days=30)

    trashed = repo.list_files(user_id, trashed=True, all_folders=True)
    assert [item.id for item in trashed] == [record.id]
    assert stored_path.is_file()

    repo.restore_file(record.id)
    active = repo.list_files(user_id, all_folders=True)
    assert [item.id for item in active] == [record.id]
    assert not active[0].is_trashed


def test_expired_trashed_file_is_purged(tmp_path: Path) -> None:
    """Files in Trash for more than 30 days are removed from SQLite and disk."""
    db, repo, storage, user_id = _services(tmp_path)
    record = storage.ingest_file(user_id, _source_file(tmp_path, "expired.pdf"))
    stored_path = Path(record.storage_path)

    repo.soft_delete_file(record.id)
    _backdate(db, "files", record.id, 31)

    removed = storage.run_startup_purge(retention_days=30)

    assert removed == 1
    assert not stored_path.exists()
    assert repo.list_files(user_id, trashed=True, all_folders=True) == []
    assert repo.get_storage_used(user_id) == 0


def test_expired_trashed_folder_cascades_disk_cleanup(tmp_path: Path) -> None:
    """Purging an expired folder removes nested folder records and stored files."""
    db, repo, storage, user_id = _services(tmp_path)
    parent = repo.create_folder(user_id, "Parent")
    child = repo.create_folder(user_id, "Child", parent.id)
    record = storage.ingest_file(user_id, _source_file(tmp_path, "nested.txt"), child.id)
    stored_path = Path(record.storage_path)

    repo.soft_delete_folder(parent.id)
    _backdate(db, "folders", parent.id, 35)

    storage.run_startup_purge(retention_days=30)

    assert not stored_path.exists()
    assert repo.list_folders(user_id, trashed=True, all_folders=True) == []
    assert repo.list_files(user_id, trashed=True, all_folders=True) == []
    assert repo.get_folder(parent.id) is None
    assert repo.get_folder(child.id) is None
