from __future__ import annotations

from pathlib import Path
from PyQt6.QtWidgets import QApplication

from app.config import THEMES_DIR
from app.data.repository import Repository


class ThemeManager:
    def __init__(
        self,
        app: QApplication,
        repo: Repository,
        user_id: int = 1,
        themes_dir: Path = THEMES_DIR,
    ) -> None:
        self.app = app
        self.repo = repo
        self.user_id = user_id
        self.themes_dir = Path(themes_dir)
        self.current_theme = "light"

    def apply_theme(self, theme: str, persist: bool = True) -> str:
        normalized = "dark" if theme == "dark" else "light"
        qss_path = self.themes_dir / f"{normalized}.qss"
        if qss_path.exists():
            self.app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
        self.current_theme = normalized
        if persist:
            self.repo.update_theme(self.user_id, normalized)
        return normalized

    def toggle_theme(self) -> str:
        next_theme = "dark" if self.current_theme == "light" else "light"
        return self.apply_theme(next_theme, persist=True)