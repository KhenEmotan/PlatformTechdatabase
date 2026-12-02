from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QVBoxLayout,
)


class SettingsDialog(QDialog):
    def __init__(
        self, theme: str, view_mode: str, used_bytes: int, quota_bytes: int,
        startup_section: str = "home", confirm_delete: bool = True,
        reduce_motion: bool = False, parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("CottonCloud settings")
        self.setMinimumWidth(400)
        self.setObjectName("SettingsDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)

        title = QLabel("Settings")
        title.setObjectName("DialogTitle")
        subtitle = QLabel("Choose how CottonCloud looks and displays your files.")
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setVerticalSpacing(12)
        self.appearance = QComboBox()
        self.appearance.addItem("Dark", "dark")
        self.appearance.addItem("Light", "light")
        self.appearance.setCurrentIndex(0 if theme == "dark" else 1)
        self.default_view = QComboBox()
        self.default_view.addItem("Grid", "grid")
        self.default_view.addItem("List", "list")
        self.default_view.setCurrentIndex(0 if view_mode == "grid" else 1)
        self.startup_page = QComboBox()
        self.startup_page.addItem("Home", "home")
        self.startup_page.addItem("Files", "all")
        self.startup_page.setCurrentIndex(0 if startup_section == "home" else 1)
        form.addRow("Appearance", self.appearance)
        form.addRow("File layout", self.default_view)
        form.addRow("Open on startup", self.startup_page)
        layout.addLayout(form)

        self.confirm_delete_checkbox = QCheckBox("Ask before permanently deleting items")
        self.confirm_delete_checkbox.setChecked(confirm_delete)
        self.reduce_motion_checkbox = QCheckBox("Reduce tab transition animations")
        self.reduce_motion_checkbox.setChecked(reduce_motion)
        layout.addWidget(self.confirm_delete_checkbox)
        layout.addWidget(self.reduce_motion_checkbox)

        self.storage_summary = QLabel(
            f"{self._format_bytes(used_bytes)} used of {self._format_bytes(quota_bytes)}"
        )
        self.storage_summary.setObjectName("SettingsStorage")
        layout.addWidget(self.storage_summary)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Save
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    @staticmethod
    def _format_bytes(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{int(value)} {unit}" if unit == "B" else f"{value:.1f} {unit}"
            value /= 1024
        return f"{value:.1f} TB"

