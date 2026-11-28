from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QLabel, QListWidget, QProgressBar, QVBoxLayout, QWidget


class Sidebar(QWidget):
    section_changed = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        self.nav_list = QListWidget()
        self.storage_bar = QProgressBar()
        self.storage_label = QLabel("0 B / 10.0 GB")

        layout.addWidget(self.nav_list)
        layout.addWidget(self.storage_bar)
        layout.addWidget(self.storage_label)

    def update_storage(self, used_bytes: int, quota_bytes: int) -> None:
        # TODO: Compute percentage and update self.storage_bar and self.storage_label
        pass