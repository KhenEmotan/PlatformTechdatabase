from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QListWidget, QStackedWidget, QTableWidget, QVBoxLayout, QWidget

from app.models import FileRecord, FolderRecord


class FileGrid(QWidget):
    folder_opened = pyqtSignal(int)
    file_opened = pyqtSignal(int)
    rename_requested = pyqtSignal(str, int, str)
    star_toggled = pyqtSignal(int)
    trash_requested = pyqtSignal(str, int)
    restore_requested = pyqtSignal(str, int)
    delete_forever_requested = pyqtSignal(str, int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)

        self.stack = QStackedWidget()
        self.grid_widget = QListWidget()
        self.table_widget = QTableWidget(0, 4)

        self.stack.addWidget(self.grid_widget)
        self.stack.addWidget(self.table_widget)
        layout.addWidget(self.stack)

    def set_view_mode(self, mode: str) -> None:
        self.stack.setCurrentIndex(1 if mode == "list" else 0)

    def populate(
        self,
        folders: list[FolderRecord],
        files: list[FileRecord],
        is_trash_view: bool = False,
    ) -> None:
        # TODO: Populate grid_widget and table_widget items
        pass