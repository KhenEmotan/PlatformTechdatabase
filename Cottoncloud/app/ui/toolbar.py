from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget
from app.ui.icons import icon


class Toolbar(QWidget):
    upload_requested = pyqtSignal()
    new_folder_requested = pyqtSignal()
    navigate_up_requested = pyqtSignal()
    sidebar_toggled = pyqtSignal()
    search_changed = pyqtSignal(str)
    view_mode_toggled = pyqtSignal(str)
    theme_toggled = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Toolbar")
        self._view_mode = "grid"

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 12, 24, 12)
        layout.setSpacing(10)

        self.menu_btn = QPushButton()
        self.menu_btn.setIcon(icon("menu"))
        self.menu_btn.setIconSize(QSize(22, 22))
        self.menu_btn.setObjectName("QuietButton")
        self.menu_btn.setToolTip("Show or hide navigation")
        self.menu_btn.clicked.connect(self.sidebar_toggled)
        layout.addWidget(self.menu_btn)

        self.up_btn = QPushButton()
        self.up_btn.setIcon(icon("back"))
        self.up_btn.setIconSize(QSize(22, 22))
        self.up_btn.setObjectName("QuietButton")
        self.up_btn.setToolTip("Go to parent folder")
        self.up_btn.clicked.connect(self.navigate_up_requested)
        layout.addWidget(self.up_btn)

        self.location_label = QLabel("Home")
        self.location_label.setObjectName("LocationLabel")
        layout.addWidget(self.location_label)

        layout.addSpacing(12)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText("Search files, photos and videos")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(240)
        self.search_input.setMaximumWidth(620)
        self.search_input.textChanged.connect(self.search_changed)
        layout.addWidget(self.search_input, 1)
        layout.addStretch(1)

        self.new_folder_btn = QPushButton("New folder")
        self.new_folder_btn.setObjectName("SecondaryButton")
        self.new_folder_btn.clicked.connect(self.new_folder_requested)
        layout.addWidget(self.new_folder_btn)

        self.upload_btn = QPushButton("\u002b  Upload")
        self.upload_btn.setObjectName("PrimaryButton")
        self.upload_btn.clicked.connect(self.upload_requested)
        layout.addWidget(self.upload_btn)

        self.view_btn = QPushButton()
        self.view_btn.setObjectName("QuietButton")
        self.view_btn.clicked.connect(self._toggle_view)
        layout.addWidget(self.view_btn)

        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("QuietButton")
        self.theme_btn.setIconSize(QSize(20, 20))
        self.set_theme_mode("dark")
        self.theme_btn.clicked.connect(self.theme_toggled)
        layout.addWidget(self.theme_btn)

        self.avatar = QLabel("C")
        self.avatar.setObjectName("Avatar")
        self.avatar.setFixedSize(38, 38)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.avatar)
        self._update_view_button()

    def set_dashboard_mode(self, is_home: bool) -> None:
        self.up_btn.setVisible(not is_home)
        self.new_folder_btn.setVisible(not is_home)

    def _toggle_view(self) -> None:
        self._view_mode = "list" if self._view_mode == "grid" else "grid"
        self._update_view_button()
        self.view_mode_toggled.emit(self._view_mode)

    def set_view_mode(self, mode: str) -> None:
        self._view_mode = "list" if mode == "list" else "grid"
        self._update_view_button()

    def _update_view_button(self) -> None:
        target = "list" if self._view_mode == "grid" else "grid"
        self.view_btn.setIcon(icon(target))
        self.view_btn.setIconSize(QSize(20, 20))
        self.view_btn.setToolTip(f"Switch to {target} view")

    def set_location(self, text: str) -> None:
        self.location_label.setText(text)

    def set_theme_mode(self, theme: str) -> None:
        is_dark = theme == "dark"
        self.theme_btn.setIcon(icon("moon" if is_dark else "sun", "#ffd45c", 20))
        self.theme_btn.setToolTip("Switch to light appearance" if is_dark else "Switch to dark appearance")
