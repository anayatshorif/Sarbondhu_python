"""Activity Log Viewer for Admin."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton
)
from PySide6.QtCore import Qt
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.activity_repository import ActivityRepository
from sar_bondhu.utils.helpers import format_date


class ActivityLogView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        header_row = __import__("PySide6.QtWidgets", fromlist=["QHBoxLayout"]).QHBoxLayout()
        title = QLabel("Activity Log")
        title.setObjectName("PageTitle")
        refresh_btn = QPushButton("↻ Refresh")
        refresh_btn.setObjectName("SecondaryBtn")
        refresh_btn.clicked.connect(self.refresh)
        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(refresh_btn)
        root.addLayout(header_row)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["Timestamp", "User Type", "User ID", "Activity"])
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

        self.refresh()

    def refresh(self):
        session = get_session()
        try:
            acts = ActivityRepository(session).get_recent(200)
        finally:
            session.close()

        self._table.setRowCount(0)
        for a in acts:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(format_date(a.created_at)))
            self._table.setItem(row, 1, QTableWidgetItem(a.user_type.title()))
            self._table.setItem(row, 2, QTableWidgetItem(str(a.user_id)))
            self._table.setItem(row, 3, QTableWidgetItem(a.activity))
        self._table.resizeRowsToContents()
