from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PyQt6.QtWidgets import QApplication

from app.data.database import Database
from app.data.repository import Repository
from app.services.storage_service import StorageService
from app.services.theme_manager import ThemeManager
from app.ui.main_window import MainWindow
from app.ui.settings_dialog import SettingsDialog


@pytest.fixture
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app
    app.processEvents()


def test_main_window_folder_navigation_and_views(tmp_path: Path, qapp) -> None:
    db = Database(tmp_path / "cottoncloud.db")
    db.initialize()
    repo = Repository(db)
    user = repo.get_default_user()
    storage = StorageService(repo, tmp_path / "vault")
    theme = ThemeManager(qapp, repo, user.id)
    theme.apply_theme("light", persist=False)

    window = MainWindow(repo, storage, theme)
    window.show()
    qapp.processEvents()

    assert window.current_section == "home"
    shortcut_labels = [
        widget.text()
        for i in range(window.shortcuts.layout().count())
        if (widget := window.shortcuts.layout().itemAt(i).widget()) is not None
    ]
    assert shortcut_labels == ["Videos", "Photos", "Personal Vault", "Scan", "More"]
    nav_labels = [window.sidebar.nav_list.item(i).text() for i in range(window.sidebar.nav_list.count())]
    assert not any("AI" in label or "Drama" in label for label in shortcut_labels + nav_labels)
    assert window.file_grid.grid_widget.count() == 0
    assert window.file_grid.empty_state.text() == "Your recent files will show up here."
    assert all(not button.icon().isNull() for button in window.shortcut_buttons)

    window.resize(960, 640)
    qapp.processEvents()
    content_width = window.shortcuts.width()
    tile_widths = sum(button.width() for button in window.shortcut_buttons)
    assert tile_widths <= content_width

    folder = repo.create_folder(user.id, "Project files")
    source = tmp_path / "clip.mp4"
    source.write_bytes(b"video")
    uploaded = storage.ingest_file(user.id, source, folder.id)

    window._change_section("all")
    qapp.processEvents()
    assert window.file_grid.grid_widget.count() == 1

    window._open_folder(folder.id)
    qapp.processEvents()
    assert window.file_grid.grid_widget.count() == 1
    assert window.file_grid.grid_widget.item(0).data(256)[1] == uploaded.id

    window.toolbar._toggle_view()
    qapp.processEvents()
    assert window.file_grid.stack.currentIndex() == 1

    window._change_section("starred")
    repo.toggle_star(uploaded.id)
    window.refresh_view()
    qapp.processEvents()
    assert window.file_grid.table_widget.rowCount() == 1

    window.close()


def test_settings_dialog_has_distinct_preferences(qapp) -> None:
    dialog = SettingsDialog("dark", "grid", 512, 1024)

    assert dialog.appearance.currentData() == "dark"
    assert dialog.default_view.currentData() == "grid"
    assert dialog.startup_page.currentData() == "home"
    assert dialog.confirm_delete_checkbox.isChecked()
    assert not dialog.reduce_motion_checkbox.isChecked()
    assert dialog.storage_summary.text() == "512 B used of 1.0 KB"


def test_user_preferences_persist(tmp_path: Path) -> None:
    db = Database(tmp_path / "settings.db")
    db.initialize()
    repo = Repository(db)
    user = repo.get_default_user()

    repo.update_preferences(user.id, "all", False, True)
    saved = repo.get_default_user()

    assert saved.startup_section == "all"
    assert not saved.confirm_delete
    assert saved.reduce_motion
