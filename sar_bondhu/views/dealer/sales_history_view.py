"""Dealer Sales History View."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit
)
from PySide6.QtCore import Qt
from sar_bondhu.services.sale_service import SaleService
from sar_bondhu.auth.session import Session
from sar_bondhu.utils.helpers import format_date, format_currency


class SalesHistoryView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Sales History")
        title.setObjectName("PageTitle")
        refresh_btn = QPushButton("↻ Refresh")
        refresh_btn.setObjectName("SecondaryBtn")
        refresh_btn.clicked.connect(self.refresh)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(refresh_btn)
        root.addLayout(header)

        # Search
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search by invoice, customer, fertilizer…")
        self._search.setMinimumHeight(36)
        self._search.textChanged.connect(self._do_search)
        root.addWidget(self._search)

        # Summary label
        self._summary_lbl = QLabel("")
        self._summary_lbl.setObjectName("Muted")
        root.addWidget(self._summary_lbl)

        # Table
        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["Invoice", "Date", "Fertilizer", "Qty", "Unit ৳", "Total ৳", "Customer"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

        self._all_sales = []
        self.refresh()

    def refresh(self):
        dealer_id = Session.user_id()
        if not dealer_id:
            return
        self._all_sales = SaleService.get_dealer_sales(dealer_id)
        self._do_search()

    def _do_search(self):
        kw = self._search.text().strip().lower() if hasattr(self, "_search") else ""
        sales = self._all_sales
        if kw:
            sales = [
                s for s in sales
                if kw in (s.invoice_no or "").lower()
                or kw in (s.customer_name or "").lower()
                or kw in (s.fertilizer.name if s.fertilizer else "").lower()
            ]

        self._table.setRowCount(0)
        total_rev = 0.0
        for s in sales:
            row = self._table.rowCount()
            self._table.insertRow(row)
            items = [
                s.invoice_no,
                format_date(s.sale_date),
                s.fertilizer.name if s.fertilizer else "",
                f"{s.quantity:.1f}",
                format_currency(s.unit_price),
                format_currency(s.total_price),
                s.customer_name or "",
            ]
            for col, val in enumerate(items):
                self._table.setItem(row, col, QTableWidgetItem(val))
            total_rev += s.total_price

        self._summary_lbl.setText(
            f"{len(sales)} records  |  Total Revenue: {format_currency(total_rev)}"
        )
