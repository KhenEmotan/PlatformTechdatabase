from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class UserSettings:
    id: int
    username: str
    storage_quota_bytes: int
    theme: str
    view_mode: str
    created_at: str
    startup_section: str = "home"
    confirm_delete: bool = True
    reduce_motion: bool = False


@dataclass(slots=True)
class FolderRecord:
    id: int
    user_id: int
    parent_id: Optional[int]
    name: str
    is_trashed: bool
    deleted_at: Optional[str]
    created_at: str
    updated_at: str


@dataclass(slots=True)
class FileRecord:
    id: int
    user_id: int
    folder_id: Optional[int]
    name: str
    storage_path: str
    extension: str
    mime_type: str
    category: str
    size_bytes: int
    is_starred: bool
    is_trashed: bool
    deleted_at: Optional[str]
    created_at: str
    updated_at: str
    is_shared: bool = False
