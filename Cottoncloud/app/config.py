from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
THEMES_DIR = ASSETS_DIR / "themes"

STORAGE_ROOT = BASE_DIR / "storage"
VAULT_DIR = STORAGE_ROOT / "vault"
DB_PATH = STORAGE_ROOT / "cottoncloud.db"

RETENTION_DAYS = 30
DEFAULT_USERNAME = "local_user"
DEFAULT_QUOTA_BYTES = 10 * 1024 * 1024 * 1024

EXTENSION_CATEGORY_MAP: dict[str, str] = {
    **{ext: "images" for ext in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".heic")},
    **{ext: "videos" for ext in (".mp4", ".mov", ".mkv", ".webm", ".avi")},
    **{ext: "audio" for ext in (".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg")},
    **{ext: "documents" for ext in (".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt")},
    **{ext: "spreadsheets" for ext in (".xls", ".xlsx", ".csv", ".ods")},
    **{ext: "presentations" for ext in (".ppt", ".pptx", ".odp")},
    **{ext: "archives" for ext in (".zip", ".rar", ".7z", ".tar", ".gz")},
    **{ext: "code" for ext in (".py", ".js", ".ts", ".html", ".css", ".json", ".md")},
}


def ensure_directories() -> None:
    """Create CottonCloud's local database and file vault directories."""
    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
