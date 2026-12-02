from __future__ import annotations

from pathlib import Path
from typing import Optional

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QFileDialog, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QProgressBar, QDialog, QVBoxLayout, QWidget,
    QInputDialog, QPushButton, QToolButton,
)

from app.data.repository import Repository
from app.models import FileRecord
from app.services.storage_service import StorageService
from app.services.theme_manager import ThemeManager
from app.ui.file_grid import FileGrid
from app.ui.icons import icon
from app.ui.sidebar import Sidebar
from app.ui.settings_dialog import SettingsDialog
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
        self.user = repo.get_default_user()
        self.current_section = self.user.startup_section
        self.home_tab = "recent"
        self.current_folder_id: Optional[int] = None

        self.setWindowTitle("CottonCloud")
        self.setMinimumSize(960, 640)
        self.resize(1280, 820)

        root = QWidget()
        root.setObjectName("AppRoot")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = Sidebar()
        right = QWidget()
        right.setObjectName("MainPanel")
        content_layout = QVBoxLayout(right)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.toolbar = Toolbar()
        content_layout.addWidget(self.toolbar)

        self.page_heading = QWidget()
        self.page_heading.setObjectName("PageHeading")
        heading_layout = QVBoxLayout(self.page_heading)
        heading_layout.setContentsMargins(30, 17, 30, 17)
        heading_layout.setSpacing(4)
        self.section_label = QLabel("YOUR CLOUD, ALL TOGETHER")
        self.section_label.setObjectName("Eyebrow")
        self.page_title = QLabel("My files")
        self.page_title.setObjectName("PageTitle")
        self.page_subtitle = QLabel("Everything you need, right where you left it.")
        self.page_subtitle.setObjectName("PageSubtitle")
        heading_layout.addWidget(self.section_label)
        heading_layout.addWidget(self.page_title)
        heading_layout.addWidget(self.page_subtitle)
        content_layout.addWidget(self.page_heading)

        self.shortcut_buttons = []
        self.shortcuts = self._build_shortcuts()
        content_layout.addWidget(self.shortcuts)

        self.home_tabs = self._build_home_tabs()
        content_layout.addWidget(self.home_tabs)

        self.file_grid = FileGrid()
        self._grid_opacity = QGraphicsOpacityEffect(self.file_grid)
        self._grid_opacity.setOpacity(1.0)
        self.file_grid.setGraphicsEffect(self._grid_opacity)
        self._tab_animation = QPropertyAnimation(self._grid_opacity, b"opacity", self)
        self._tab_animation.setDuration(220)
        self._tab_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        content_layout.addWidget(self.file_grid, stretch=1)

        self.home_overview = self._build_home_overview()
        content_layout.addWidget(self.home_overview)

        self.status_label = QLabel("All changes saved")
        self.status_label.setObjectName("StatusLabel")
        content_layout.addWidget(self.status_label)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(right, stretch=1)
        self.setCentralWidget(root)
        self._connect_signals()

        self.toolbar.set_view_mode(self.user.view_mode)
        self.toolbar.set_theme_mode(self.theme_manager.current_theme)
        self.file_grid.set_view_mode(self.user.view_mode)
        self.refresh_view()

    def _build_shortcuts(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("QuickActions")
        row = QHBoxLayout(panel)
        row.setContentsMargins(30, 2, 30, 16)
        row.setSpacing(12)
        shortcuts = [
            ("Videos", "videos", "video"),
            ("Photos", "photos", "image"),
            ("Personal Vault", "vault", "vault"),
            ("Scan", "scan", "scan"),
            ("More", "all", "more"),
        ]
        for label, section, icon_name in shortcuts:
            button = QToolButton()
            button.setObjectName("ShortcutButton")
            button.setText(label)
            button.setIcon(icon(icon_name))
            button.setIconSize(QSize(30, 30))
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setMinimumHeight(92)
            button.setFixedWidth(172)
            button.clicked.connect(lambda checked=False, key=section: self._open_shortcut(key))
            row.addWidget(button)
            self.shortcut_buttons.append(button)
        row.addStretch(1)
        return panel

    def _build_home_tabs(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("HomeTabsPanel")
        row = QHBoxLayout(panel)
        row.setContentsMargins(30, 10, 30, 0)
        row.setSpacing(24)
        self.home_tab_buttons = {}
        for label, key in (("Recent", "recent"), ("Starred", "starred"), ("Offline", "offline")):
            button = QPushButton(label)
            button.setObjectName("HomeTab")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, tab=key: self._select_home_tab(tab))
            row.addWidget(button)
            self.home_tab_buttons[key] = button
        row.addStretch(1)
        return panel

    def _build_home_overview(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("HomeOverview")
        row = QHBoxLayout(panel)
        row.setContentsMargins(30, 18, 30, 24)
        row.setSpacing(18)

        library = QFrame()
        library.setObjectName("OverviewCard")
        library_layout = QVBoxLayout(library)
        library_layout.setContentsMargins(22, 18, 22, 18)
        library_layout.setSpacing(8)
        library_title = QLabel("Your library")
        library_title.setObjectName("CardTitle")
        self.library_summary = QLabel("0 files  ·  0 folders")
        self.library_summary.setObjectName("PageSubtitle")
        browse_button = QPushButton("Browse files")
        browse_button.setObjectName("TextButton")
        browse_button.clicked.connect(lambda: self._change_section("all"))
        library_layout.addWidget(library_title)
        library_layout.addWidget(self.library_summary)
        library_layout.addStretch(1)
        library_layout.addWidget(browse_button, 0, Qt.AlignmentFlag.AlignLeft)

        storage = QFrame()
        storage.setObjectName("OverviewCard")
        storage_layout = QVBoxLayout(storage)
        storage_layout.setContentsMargins(22, 18, 22, 18)
        storage_layout.setSpacing(8)
        storage_title = QLabel("Storage")
        storage_title.setObjectName("CardTitle")
        self.storage_summary = QLabel("0 B used")
        self.storage_summary.setObjectName("PageSubtitle")
        self.home_storage_bar = QProgressBar()
        self.home_storage_bar.setObjectName("HomeStorageBar")
        self.home_storage_bar.setRange(0, 1000)
        self.home_storage_bar.setTextVisible(False)
        storage_button = QPushButton("Storage details")
        storage_button.setObjectName("TextButton")
        storage_button.clicked.connect(self._show_storage_details)
        storage_layout.addWidget(storage_title)
        storage_layout.addWidget(self.storage_summary)
        storage_layout.addWidget(self.home_storage_bar)
        storage_layout.addStretch(1)
        storage_layout.addWidget(storage_button, 0, Qt.AlignmentFlag.AlignLeft)

        row.addWidget(library, 1)
        row.addWidget(storage, 1)
        return panel

    def _open_shortcut(self, key: str) -> None:
        if key == "upload":
            self._upload_files()
        elif key == "scan":
            self._upload_files()
        else:
            self._change_section(key)

    def _select_home_tab(self, tab: str) -> None:
        self.home_tab = tab
        for key, button in self.home_tab_buttons.items():
            button.setChecked(key == tab)
        self.refresh_view()
        self._animate_tab_change()

    def _animate_tab_change(self) -> None:
        if self.user.reduce_motion:
            self._tab_animation.stop()
            self._grid_opacity.setOpacity(1.0)
            return
        self._tab_animation.stop()
        self._grid_opacity.setOpacity(0.35)
        self._tab_animation.setStartValue(0.35)
        self._tab_animation.setEndValue(1.0)
        self._tab_animation.start()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if not hasattr(self, "shortcuts"):
            return
        layout = self.shortcuts.layout()
        margins = layout.contentsMargins()
        gaps = layout.spacing() * (len(self.shortcut_buttons) - 1)
        available = self.shortcuts.width() - margins.left() - margins.right() - gaps
        tile_width = max(104, min(172, available // max(1, len(self.shortcut_buttons))))
        for button in self.shortcut_buttons:
            button.setFixedWidth(tile_width)

    def _connect_signals(self) -> None:
        self.sidebar.section_changed.connect(self._change_section)
        self.sidebar.folder_requested.connect(self._open_folder)
        self.sidebar.new_folder_requested.connect(self._create_folder)
        self.sidebar.settings_requested.connect(self._open_settings)
        self.sidebar.storage_details_requested.connect(self._show_storage_details)
        self.toolbar.upload_requested.connect(self._upload_files)
        self.toolbar.new_folder_requested.connect(self._create_folder)
        self.toolbar.navigate_up_requested.connect(self._navigate_up)
        self.toolbar.search_changed.connect(self.refresh_view)
        self.toolbar.view_mode_toggled.connect(self._set_view_mode)
        self.toolbar.theme_toggled.connect(self._toggle_theme)
        self.toolbar.sidebar_toggled.connect(lambda: self.sidebar.setVisible(not self.sidebar.isVisible()))

        self.file_grid.folder_opened.connect(self._open_folder)
        self.file_grid.file_opened.connect(self._open_file)
        self.file_grid.rename_requested.connect(self._rename)
        self.file_grid.star_toggled.connect(self._toggle_star)
        self.file_grid.share_toggled.connect(self._toggle_share)
        self.file_grid.trash_requested.connect(self._move_to_trash)
        self.file_grid.restore_requested.connect(self._restore)
        self.file_grid.delete_forever_requested.connect(self._delete_forever)

    def _change_section(self, section: str) -> None:
        self.current_section = section
        self.current_folder_id = None
        self.toolbar.search_input.clear()
        self.sidebar.select_key(section)
        self.refresh_view()
        self._animate_tab_change()

    def _open_settings(self) -> None:
        used = self.repo.get_storage_used(self.user.id)
        dialog = SettingsDialog(
            self.theme_manager.current_theme, self.user.view_mode, used,
            self.user.storage_quota_bytes, startup_section=self.user.startup_section,
            confirm_delete=self.user.confirm_delete, reduce_motion=self.user.reduce_motion,
            parent=self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        theme = str(dialog.appearance.currentData())
        view_mode = str(dialog.default_view.currentData())
        startup_section = str(dialog.startup_page.currentData())
        self.theme_manager.apply_theme(theme)
        self.toolbar.set_theme_mode(theme)
        self._set_view_mode(view_mode)
        self.repo.update_preferences(
            self.user.id, startup_section, dialog.confirm_delete_checkbox.isChecked(),
            dialog.reduce_motion_checkbox.isChecked(),
        )
        self.user = self.repo.get_default_user()

    def _toggle_theme(self) -> None:
        theme = self.theme_manager.toggle_theme()
        self.toolbar.set_theme_mode(theme)

    def _show_storage_details(self) -> None:
        used = self.repo.get_storage_used(self.user.id)
        quota = self.user.storage_quota_bytes
        QMessageBox.information(self, "Storage", f"{self.sidebar._format_bytes(used)} used of {self.sidebar._format_bytes(quota)}.")

    def _open_folder(self, folder_id: int) -> None:
        if self.current_section == "trash":
            self.statusBar().showMessage("Restore a folder before opening it.", 3500)
            return
        self.current_section = "all"
        self.current_folder_id = folder_id
        self.sidebar.select_key(f"folder:{folder_id}")
        self.refresh_view()

    def _navigate_up(self) -> None:
        if self.current_folder_id is None:
            if self.current_section != "all":
                self._change_section("all")
            return
        folder = self.repo.get_folder(self.current_folder_id)
        self.current_folder_id = folder.parent_id if folder else None
        self.refresh_view()

    def _set_view_mode(self, mode: str) -> None:
        self.file_grid.set_view_mode(mode)
        self.repo.update_view_mode(self.user.id, mode)

    def _folder_location(self) -> str:
        if self.current_folder_id is None:
            return "My files"
        names: list[str] = []
        folder = self.repo.get_folder(self.current_folder_id)
        while folder:
            names.append(folder.name)
            folder = self.repo.get_folder(folder.parent_id) if folder.parent_id is not None else None
        return " / ".join(["My files", *reversed(names)])

    def refresh_view(self, *_args) -> None:
        query = self.toolbar.search_input.text().strip()
        user_id = self.user.id
        trashed = self.current_section == "trash"
        is_home = self.current_section == "home"
        all_folders = self.current_section in {"recent", "shared", "starred", "trash", "home", "vault"}
        self.page_heading.setVisible(not is_home)
        self.shortcuts.setVisible(is_home)
        self.home_tabs.setVisible(is_home)
        self.home_overview.setVisible(is_home)
        self.toolbar.set_dashboard_mode(is_home)
        if is_home:
            self.toolbar.location_label.hide()
            for key, button in self.home_tab_buttons.items():
                button.setChecked(key == self.home_tab)
            if self.home_tab == "recent":
                folders = []
                files = self.repo.list_files(user_id, search_query=query, all_folders=True, recent=True)
                title, subtitle, location = "Recent", "Your recent files will show up here.", "Home"
            elif self.home_tab == "starred":
                folders = []
                files = self.repo.list_files(user_id, search_query=query, starred_only=True, all_folders=True)
                title, subtitle, location = "Starred", "Your starred files will show up here.", "Home"
            else:
                folders = []
                files = self.repo.list_files(user_id, search_query=query, all_folders=True)
                title, subtitle, location = "Offline", "Files stored on this device will show up here.", "Home"
        elif self.current_section == "trash":
            self.toolbar.location_label.show()
            folders = self.repo.list_folders(user_id, trashed=True, search_query=query, all_folders=True)
            files = self.repo.list_files(user_id, trashed=True, search_query=query, all_folders=True)
            title, subtitle = "Trash", "Deleted items stay here for 30 days."
            location = "Trash"
        elif self.current_section in {"photos", "videos"}:
            self.toolbar.location_label.show()
            folders = []
            category = "images" if self.current_section == "photos" else "videos"
            files = self.repo.list_files(user_id, category=category, search_query=query, all_folders=True)
            title = "Photos" if self.current_section == "photos" else "Videos"
            subtitle = "Your images in one place." if self.current_section == "photos" else "Your videos in one place."
            location = title
        elif self.current_section == "recent":
            self.toolbar.location_label.show()
            folders = []
            files = self.repo.list_files(user_id, search_query=query, all_folders=True, recent=True)
            title, subtitle = "Recent", "Your latest files, all in one place."
            location = "Recent"
        elif self.current_section == "starred":
            self.toolbar.location_label.show()
            folders = []
            files = self.repo.list_files(user_id, search_query=query, starred_only=True, all_folders=True)
            title, subtitle = "Favorites", "The files you reach for most."
            location = "Favorites"
        elif self.current_section == "shared":
            self.toolbar.location_label.show()
            folders = []
            files = self.repo.list_files(user_id, search_query=query, shared_only=True, all_folders=True)
            title, subtitle = "Shared with me", "Files you've marked as shared."
            location = "Shared"
        elif self.current_section == "vault":
            self.toolbar.location_label.show()
            folders = []
            files = self.repo.list_files(user_id, search_query=query, all_folders=True)
            title, subtitle, location = "Personal Vault", "Your files stored on this device.", "Personal Vault"
        else:
            self.toolbar.location_label.show()
            folders = self.repo.list_folders(
                user_id, parent_id=self.current_folder_id, search_query=query
            )
            files = self.repo.list_files(
                user_id, folder_id=self.current_folder_id, search_query=query
            )
            location = self._folder_location()
            title = self.repo.get_folder(self.current_folder_id).name if self.current_folder_id else "My files"
            subtitle = "Everything you need, right where you left it." if self.current_folder_id is None else "Files in this folder."
            if self.current_folder_id is None:
                title = "My files"

        self.page_title.setText(title)
        self.page_subtitle.setText(subtitle)
        self.toolbar.set_location(location)
        empty_message = subtitle if is_home else None
        self.file_grid.populate(folders, files, is_trash_view=trashed, empty_message=empty_message)
        self.sidebar.set_folders(self.repo.list_folders(user_id))
        self.sidebar.select_key(
            f"folder:{self.current_folder_id}" if self.current_folder_id is not None
            else self.current_section
        )
        quota = self.user.storage_quota_bytes
        self.sidebar.update_storage(self.repo.get_storage_used(user_id), quota)
        all_files = self.repo.list_files(user_id, all_folders=True)
        all_library_folders = self.repo.list_folders(user_id, all_folders=True)
        used = self.repo.get_storage_used(user_id)
        self.library_summary.setText(
            f"{len(all_files)} files  ·  {len(all_library_folders)} folders"
        )
        self.storage_summary.setText(
            f"{self.sidebar._format_bytes(used)} of {self.sidebar._format_bytes(quota)} used"
        )
        self.home_storage_bar.setValue(min(1000, round(used / max(1, quota) * 1000)))
        self.status_label.setText(f"{len(folders) + len(files)} items | All changes saved")

    def _create_folder(self) -> None:
        parent_id = self.current_folder_id if self.current_section == "all" else None
        name, accepted = QInputDialog.getText(self, "New folder", "Folder name:")
        if not accepted:
            return
        name = name.strip()
        if not name:
            return
        try:
            self.repo.create_folder(self.user.id, name, parent_id)
        except Exception as exc:
            QMessageBox.warning(self, "Couldn't create folder", str(exc))
            return
        self.refresh_view()
        self.statusBar().showMessage(f"Created folder: {name}", 3000)

    def _upload_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, "Add files to CottonCloud")
        if not paths:
            return
        current = self.repo.get_storage_used(self.user.id)
        added = 0
        failures: list[str] = []
        folder_id = self.current_folder_id if self.current_section == "all" else None
        for raw_path in paths:
            path = Path(raw_path)
            try:
                if current + path.stat().st_size > self.user.storage_quota_bytes:
                    failures.append(f"{path.name}: storage quota reached")
                    continue
                record = self.storage_service.ingest_file(self.user.id, path, folder_id)
                current += record.size_bytes
                added += 1
            except (OSError, ValueError) as exc:
                failures.append(f"{path.name}: {exc}")
        self.refresh_view()
        if failures:
            QMessageBox.warning(self, "Some files were not added", "\n".join(failures[:8]))
        if added:
            self.statusBar().showMessage(f"Added {added} file{'s' if added != 1 else ''} to CottonCloud", 4000)

    def _open_file(self, file_id: int) -> None:
        records = self.repo.list_files(self.user.id, all_folders=True, trashed=False)
        record = next((item for item in records if item.id == file_id), None)
        if record is None:
            self.statusBar().showMessage("Restore this file before opening it.", 3500)
            return
        path = Path(record.storage_path)
        if not path.exists():
            QMessageBox.warning(self, "File unavailable", f"The stored file could not be found:\n{path}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _rename(self, kind: str, item_id: int, current_name: str) -> None:
        name, accepted = QInputDialog.getText(self, "Rename", "New name:", text=current_name)
        if not accepted or not name.strip() or name.strip() == current_name:
            return
        if kind == "folder":
            self.repo.rename_folder(item_id, name)
        else:
            self.repo.rename_file(item_id, name)
        self.refresh_view()

    def _toggle_star(self, file_id: int) -> None:
        starred = self.repo.toggle_star(file_id)
        self.refresh_view()
        self.statusBar().showMessage("Added to Favorites" if starred else "Removed from Favorites", 2500)

    def _toggle_share(self, file_id: int) -> None:
        shared = self.repo.toggle_share(file_id)
        self.refresh_view()
        self.statusBar().showMessage("Marked as shared" if shared else "Sharing removed", 2500)

    def _move_to_trash(self, kind: str, item_id: int) -> None:
        if kind == "folder":
            self.repo.soft_delete_folder(item_id)
        else:
            self.repo.soft_delete_file(item_id)
        self.refresh_view()
        self.statusBar().showMessage("Moved to Trash", 2500)

    def _restore(self, kind: str, item_id: int) -> None:
        if kind == "folder":
            self.repo.restore_folder(item_id)
        else:
            self.repo.restore_file(item_id)
        self.refresh_view()
        self.statusBar().showMessage("Item restored", 2500)

    def _delete_forever(self, kind: str, item_id: int) -> None:
        if self.user.confirm_delete:
            answer = QMessageBox.question(
                self, "Delete permanently?",
                "This item and its stored contents will be removed permanently.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        if kind == "folder":
            self.storage_service.delete_folder_permanently(item_id)
        else:
            self.storage_service.delete_file_permanently(item_id)
        self.refresh_view()
        self.statusBar().showMessage("Deleted permanently", 3000)
