from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPushButton, QWidget


class Toolbar(QWidget):
    upload_requested = pyqtSignal()
    new_folder_requested = pyqtSignal()
    navigate_up_requested = pyqtSignal()
    search_changed = pyqtSignal(str)
    view_mode_toggled = pyqtSignal(str)
    theme_toggled = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Toolbar")

        layout = QHBoxLayout(self)
        self.up_btn = QPushButton("Back")
        self.upload_btn = QPushButton("Upload")
        self.new_folder_btn = QPushButton("New Folder")
        self.search_input = QLineEdit()
        self.view_btn = QPushButton("List View")
        self.theme_btn = QPushButton("Dark Mode")

        for widget in (
            self.up_btn,
            self.upload_btn,
            self.new_folder_btn,
            self.search_input,
            self.view_btn,
            self.theme_btn,
        ):
            layout.addWidget(widget)