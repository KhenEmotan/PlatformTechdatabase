from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
THEMES_DIR = ASSETS_DIR / "themes"

STORAGE_ROOT = BASE_DIR / "storage"
VAULT_DIR = STORAGE_ROOT / "vault"
DB_PATH = STORAGE_ROOT / "terabox_clone.db"

RETENTION_DAYS = 30
DEFAULT_USERNAME = "local_user"
DEFAULT_QUOTA_BYTES = 10 * 1024 * 1024 * 1024  # 10 GB

EXTENSION_CATEGORY_MAP: dict[str, str] = {
    # TODO: Map file extensions (e.g., ".png", ".mp4", ".pdf") to categories
}


def ensure_directories() -> None:
    """Create local storage and vault folders if they do not exist."""
    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    VAULT_DIR.mkdir(parents=True, exist_ok=True)