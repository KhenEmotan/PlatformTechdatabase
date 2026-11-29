from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QListView, QListWidget,
    QMenu, QListWidgetItem, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget,
)

from app.models import FileRecord, FolderRecord
from app.ui.icons import icon


class FileGrid(QWidget):
    folder_opened = pyqtSignal(int)
    file_opened = pyqtSignal(int)
    rename_requested = pyqtSignal(str, int, str)
    star_toggled = pyqtSignal(int)
    share_toggled = pyqtSignal(int)
    trash_requested = pyqtSignal(str, int)
    restore_requested = pyqtSignal(str, int)
    delete_forever_requested = pyqtSignal(str, int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("FileGridPanel")
        self._trash_view = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 8)
        self.stack = QStackedWidget()

        self.grid_widget = QListWidget()
        self.grid_widget.setObjectName("FileGrid")
        self.grid_widget.setViewMode(QListView.ViewMode.IconMode)
        self.grid_widget.setResizeMode(QListView.ResizeMode.Adjust)
        self.grid_widget.setMovement(QListView.Movement.Static)
        self.grid_widget.setWrapping(True)
        self.grid_widget.setWordWrap(True)
        self.grid_widget.setIconSize(QSize(44, 44))
        self.grid_widget.setGridSize(QSize(184, 142))
        self.grid_widget.setSpacing(12)
        self.grid_widget.setUniformItemSizes(True)
        self.grid_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.grid_widget.itemDoubleClicked.connect(self._open_grid_item)
        self.grid_widget.customContextMenuRequested.connect(self._show_grid_menu)

        self.table_widget = QTableWidget(0, 4)
        self.table_widget.setObjectName("FileTable")
        self.table_widget.setHorizontalHeaderLabels(["Name", "Last modified", "Size", "Type"])
        self.table_widget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_widget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_widget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_widget.setShowGrid(False)
        self.table_widget.verticalHeader().setVisible(False)
        self.table_widget.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, 4):
            self.table_widget.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        self.table_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table_widget.itemDoubleClicked.connect(self._open_table_item)
        self.table_widget.customContextMenuRequested.connect(self._show_table_menu)

        self.stack.addWidget(self.grid_widget)
        self.stack.addWidget(self.table_widget)
        layout.addWidget(self.stack, stretch=1)

        self.empty_state = QLabel()
        self.empty_state.setObjectName("EmptyState")
        self.empty_state.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_state.setWordWrap(True)
        layout.addWidget(self.empty_state, stretch=1)

    def set_view_mode(self, mode: str) -> None:
        self.stack.setCurrentIndex(1 if mode == "list" else 0)

    def populate(
        self, folders: list[FolderRecord], files: list[FileRecord], is_trash_view: bool = False,
        empty_message: str | None = None,
    ) -> None:
        self._trash_view = is_trash_view
        self.grid_widget.clear()
        self.table_widget.setRowCount(0)
        entries = [("folder", folder) for folder in folders] + [("file", file) for file in files]
        self.empty_state.setVisible(not entries)
        self.stack.setVisible(bool(entries))
        self.empty_state.setText(empty_message or (
            "Trash is empty" if is_trash_view else "Nothing here yet\nUpload a file or create a folder to get started."
        ))

        for kind, record in entries:
            icon = self._icon(kind, getattr(record, "category", ""))
            grid_item = self._make_item(kind, record)
            grid_item.setIcon(icon)
            self.grid_widget.addItem(grid_item)

            row = self.table_widget.rowCount()
            self.table_widget.insertRow(row)
            name_item = QTableWidgetItem(record.name)
            name_item.setIcon(icon)
            name_item.setData(Qt.ItemDataRole.UserRole, self._record_data(kind, record))
            name_item.setToolTip(record.name)
            modified = record.updated_at or record.created_at
            size = self._format_size(record.size_bytes) if kind == "file" else "-"
            type_label = record.category.title() if kind == "file" else "Folder"
            values = (name_item, QTableWidgetItem(modified), QTableWidgetItem(size), QTableWidgetItem(type_label))
            for col, value in enumerate(values):
                if col:
                    value.setData(Qt.ItemDataRole.UserRole, self._record_data(kind, record))
                self.table_widget.setItem(row, col, value)
            self.table_widget.setRowHeight(row, 48)

        self.table_widget.sortItems(0, Qt.SortOrder.AscendingOrder)

    def _record_data(self, kind: str, record: FolderRecord | FileRecord) -> tuple:
        return (
            kind, record.id, record.name,
            bool(getattr(record, "is_starred", False)),
            bool(getattr(record, "is_shared", False)),
        )

    def _make_item(self, kind: str, record: FolderRecord | FileRecord) -> QListWidgetItem:
        details = (
            f"{record.category.title()}  |  {self._format_size(record.size_bytes)}"
            if kind == "file" else "Folder"
        )
        item = QListWidgetItem(f"{record.name}\n{details}")
        item.setData(Qt.ItemDataRole.UserRole, self._record_data(kind, record))
        item.setToolTip(f"{record.name}\n{details}")
        return item

    @staticmethod
    def _icon(kind: str, category: str) -> QIcon:
        if kind == "folder":
            return icon("folder", "#79a7ff", 44)
        names = {
            "images": "image", "videos": "video", "audio": "audio",
            "archives": "archive", "documents": "document", "spreadsheets": "document",
            "presentations": "document", "code": "generic",
        }
        tint = "#84aaff" if category in {"images", "videos"} else "#a9b8d0"
        return icon(names.get(category, "generic"), tint, 44)

    @staticmethod
    def _format_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{int(value)} {unit}" if unit == "B" else f"{value:.1f} {unit}"
            value /= 1024
        return "0 B"

    def _open_grid_item(self, item: QListWidgetItem) -> None:
        self._open_data(item.data(Qt.ItemDataRole.UserRole))

    def _open_table_item(self, item: QTableWidgetItem) -> None:
        row_item = self.table_widget.item(item.row(), 0)
        self._open_data(row_item.data(Qt.ItemDataRole.UserRole) if row_item else None)

    def _open_data(self, data: object) -> None:
        if not data:
            return
        kind, record_id, _name = data[:3]
        if kind == "folder":
            self.folder_opened.emit(int(record_id))
        else:
            self.file_opened.emit(int(record_id))

    def _show_grid_menu(self, pos) -> None:
        item = self.grid_widget.itemAt(pos)
        if item is None:
            return
        self.grid_widget.setCurrentItem(item)
        self._context_menu(item.data(Qt.ItemDataRole.UserRole), self.grid_widget.mapToGlobal(pos))

    def _show_table_menu(self, pos) -> None:
        item = self.table_widget.itemAt(pos)
        if item is None:
            return
        self.table_widget.selectRow(item.row())
        selected = self.table_widget.item(item.row(), 0)
        self._context_menu(
            selected.data(Qt.ItemDataRole.UserRole) if selected else None,
            self.table_widget.viewport().mapToGlobal(pos),
        )

    def _context_menu(self, data: object, global_pos) -> None:
        if not data:
            return
        kind, record_id, name = data[:3]
        starred = bool(data[3]) if len(data) > 3 else False
        shared = bool(data[4]) if len(data) > 4 else False
        menu = QMenu(self)

        if self._trash_view:
            restore = menu.addAction("Restore")
            delete = menu.addAction("Delete permanently")
            chosen = menu.exec(global_pos)
            if chosen == restore:
                self.restore_requested.emit(kind, int(record_id))
            elif chosen == delete:
                self.delete_forever_requested.emit(kind, int(record_id))
            return

        rename = menu.addAction("Rename")
        star = share = None
        if kind == "file":
            star = menu.addAction("Remove from Favorites" if starred else "Add to Favorites")
            share = menu.addAction("Stop sharing" if shared else "Share")
            menu.addSeparator()
        trash = menu.addAction("Move to Trash")
        chosen = menu.exec(global_pos)
        if chosen == rename:
            self.rename_requested.emit(kind, int(record_id), str(name))
        elif chosen == star:
            self.star_toggled.emit(int(record_id))
        elif chosen == share:
            self.share_toggled.emit(int(record_id))
        elif chosen == trash:
            self.trash_requested.emit(kind, int(record_id))
