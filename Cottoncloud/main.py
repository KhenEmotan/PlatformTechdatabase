from __future__ import annotations

import sys
from PyQt6.QtWidgets import QApplication

from app.config import RETENTION_DAYS, ensure_directories
from app.data.database import Database
from app.data.repository import Repository
from app.services.storage_service import StorageService
from app.services.theme_manager import ThemeManager
from app.ui.main_window import MainWindow


def main() -> int:
    """Bootstrap directories, database, startup purge, theme, and main window."""
    ensure_directories()

    db = Database()
    db.initialize()

    repo = Repository(db)
    storage_service = StorageService(repo)
    storage_service.run_startup_purge(retention_days=RETENTION_DAYS)

    user = repo.get_default_user()

    app = QApplication(sys.argv)
    app.setApplicationName("CottonCloud")
    theme_manager = ThemeManager(app, repo, user.id)
    theme_manager.apply_theme(user.theme, persist=False)

    window = MainWindow(repo, storage_service, theme_manager)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
