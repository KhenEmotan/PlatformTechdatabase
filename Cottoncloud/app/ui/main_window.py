from __future__ import annotations

from typing import Optional
from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QVBoxLayout, QWidget

from app.data.repository import Repository
from app.services.storage_service import StorageService
from app.services.theme_manager import ThemeManager
from app.ui.file_grid import FileGrid
from app.ui.sidebar import Sidebar
from app.ui.toolbar import Toolbar


class MainWindow(QMainWindow):
    def __init__(
        self,
        repo: Repository,
        storage_service: StorageService,
        theme_manager: ThemeManager,
    ) -> None:
        super().__init__()
        self.repo = repo
        self.storage_service = storage_service
        self.theme_manager = theme_manager

        self.current_section = "all"
        self.current_folder_id: Optional[int] = None

        self.setWindowTitle("TeraBox Clone")
        self.resize(1120, 720)

        root = QWidget()
        root_layout = QHBoxLayout(root)

        self.sidebar = Sidebar()
        self.toolbar = Toolbar()
        self.file_grid = FileGrid()

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(self.toolbar)
        content_layout.addWidget(self.file_grid, stretch=1)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(content, stretch=1)
        self.setCentralWidget(root)

        self._connect_signals()

    def _connect_signals(self) -> None:
        # TODO: Connect sidebar, toolbar, and file_grid signals
        pass

    def refresh_view(self) -> None:
        # TODO: Query repository and populate file_grid
        pass