from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QProgressBar,
    QPushButton, QVBoxLayout, QWidget,
)
from app.config import ASSETS_DIR
from app.ui.icons import icon


class Sidebar(QWidget):
    section_changed = pyqtSignal(str)
    folder_requested = pyqtSignal(int)
    new_folder_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    storage_details_requested = pyqtSignal()

    SECTIONS = [
        ("Home", "home", "\u2302"),
        ("Files", "all", "\u25a1"),
        ("Photos", "photos", "\u25ce"),
        ("Videos", "videos", "\u25b6"),
        ("Personal Vault", "vault", "\u25a0"),
        ("Share", "shared", "\u2197"),
        ("Favorites", "starred", "\u2606"),
        ("Trash", "trash", "\u25b1"),
    ]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(264)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 20, 18, 16)
        layout.setSpacing(7)

        self.brand = QLabel()
        self.brand.setObjectName("Brand")
        logo = QPixmap(str(ASSETS_DIR / "cottoncloud-logo.png"))
        if not logo.isNull():
            self.brand.setPixmap(logo.scaled(
                QSize(228, 88), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
            self.brand.setFixedHeight(100)
            self.brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.brand)

        self.nav_list = QListWidget()
        self.nav_list.setObjectName("Navigation")
        self.nav_list.setIconSize(QSize(20, 20))
        self.nav_list.setSpacing(3)
        self.nav_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.nav_list, stretch=1)

        self.storage_card = QFrame()
        self.storage_card.setObjectName("StorageCard")
        storage_layout = QVBoxLayout(self.storage_card)
        storage_layout.setContentsMargins(14, 13, 14, 12)
        storage_layout.setSpacing(8)
        self.storage_title = QLabel("Storage")
        self.storage_title.setObjectName("StorageTitle")
        storage_layout.addWidget(self.storage_title)
        self.storage_bar = QProgressBar()
        self.storage_bar.setObjectName("StorageBar")
        self.storage_bar.setRange(0, 1000)
        self.storage_bar.setTextVisible(False)
        storage_layout.addWidget(self.storage_bar)
        self.storage_label = QLabel("0 B of 0 B used")
        self.storage_label.setObjectName("StorageLabel")
        storage_layout.addWidget(self.storage_label)
        self.storage_details = QPushButton("Upgrade")
        self.storage_details.setObjectName("StorageDetailsButton")
        self.storage_details.clicked.connect(self.storage_details_requested)
        storage_layout.addWidget(self.storage_details)
        layout.addWidget(self.storage_card)

        self.settings_button = QPushButton("Settings")
        self.settings_button.setIcon(icon("settings", "#8d97ab", 20))
        self.settings_button.setObjectName("SettingsButton")
        self.settings_button.clicked.connect(self.settings_requested)
        layout.addWidget(self.settings_button)
        self.set_folders([])

    def set_folders(self, folders: list) -> None:
        self.nav_list.clear()
        icons = {
            "home": "home", "all": "folder", "photos": "image", "videos": "video",
            "vault": "vault", "shared": "share", "starred": "star", "trash": "trash",
        }
        for label, key, icon_name in self.SECTIONS:
            item = QListWidgetItem(label)
            item.setIcon(icon(icons[key], "#8d97ab", 20))
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.nav_list.addItem(item)

        header = QListWidgetItem("YOUR FOLDERS")
        header.setFlags(Qt.ItemFlag.NoItemFlags)
        header.setData(Qt.ItemDataRole.UserRole, "folder-header")
        self.nav_list.addItem(header)
        for folder in folders:
            item = QListWidgetItem(folder.name)
            item.setIcon(icon("folder", "#8d97ab", 18))
            item.setData(Qt.ItemDataRole.UserRole, f"folder:{folder.id}")
            self.nav_list.addItem(item)
        add_item = QListWidgetItem("New folder")
        add_item.setIcon(icon("more", "#8d97ab", 18))
        add_item.setData(Qt.ItemDataRole.UserRole, "new-folder")
        self.nav_list.addItem(add_item)

    def select_key(self, key: str) -> None:
        for row in range(self.nav_list.count()):
            item = self.nav_list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == key:
                self.nav_list.setCurrentItem(item)
                return

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        key = item.data(Qt.ItemDataRole.UserRole)
        if key == "new-folder":
            self.new_folder_requested.emit()
        elif isinstance(key, str) and key.startswith("folder:"):
            self.folder_requested.emit(int(key.split(":", 1)[1]))
        elif key not in (None, "folder-header"):
            self.section_changed.emit(str(key))

    def update_storage(self, used_bytes: int, quota_bytes: int) -> None:
        quota_bytes = max(1, quota_bytes)
        used_bytes = max(0, used_bytes)
        self.storage_bar.setValue(min(1000, round(used_bytes / quota_bytes * 1000)))
        self.storage_label.setText(
            f"{self._format_bytes(used_bytes)} of {self._format_bytes(quota_bytes)} used"
        )

    @staticmethod
    def _format_bytes(size: int) -> str:
        units = ("B", "KB", "MB", "GB", "TB")
        value = float(size)
        for unit in units:
            if value < 1024 or unit == "TB":
                return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
            value /= 1024
        return f"{value:.1f} TB"
