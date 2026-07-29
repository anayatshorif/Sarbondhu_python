"""Admin Dashboard — overview stats and recent activities."""
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt
from sar_bondhu.widgets.stat_card import StatCard
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.services.sale_service import SaleService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.activity_repository import ActivityRepository
from sar_bondhu.utils.helpers import format_date, format_currency
from sar_bondhu.utils.styles import GREEN_PRIMARY, RED_ALERT, ORANGE_WARN


class AdminDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(14)

        # Page title
        title_row = QHBoxLayout()
        title = QLabel("Admin Dashboard")
        title.setObjectName("PageTitle")
        self._date_lbl = QLabel("")
        self._date_lbl.setObjectName("Muted")
        title_row.addWidget(title)
        title_row.addStretch()
        title_row.addWidget(self._date_lbl)
        root.addLayout(title_row)

        # Scroll container
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        container = QWidget()
        cl = QVBoxLayout(container)
        cl.setSpacing(14)
        cl.setContentsMargins(0, 0, 8, 0)
        scroll.setWidget(container)
        root.addWidget(scroll)

        # ── Stat Cards ────────────────────────────────────────────
        self._stat_fertilizers = StatCard("Total Fertilizers", "0", accent_color=GREEN_PRIMARY)
        self._stat_dealers = StatCard("Total Dealers", "0", accent_color="#1565C0")
        self._stat_sales = StatCard("Total Sales", "0", accent_color="#6A1B9A")
        self._stat_stock = StatCard("Total Stock (Bags)", "0", accent_color="#E65100")

        # Responsive stat layout
        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)
        for card in [self._stat_fertilizers, self._stat_dealers,
                     self._stat_sales, self._stat_stock]:
            card.setMinimumWidth(140)
            card.setMaximumWidth(200)
            stats_row.addWidget(card)
        stats_row.addStretch()
        cl.addLayout(stats_row)

        # ── Low Stock ──────────────────────────────────────────────
        low_title = QLabel("⚠  Low Stock Dealers (≤ 10 bags)")
        low_title.setObjectName("SectionTitle")
        low_title.setStyleSheet(f"color: {ORANGE_WARN}; font-size: 12px; font-weight: bold;")
        cl.addWidget(low_title)

        self._low_table = self._make_table(
            ["Dealer", "Fertilizer", "Remaining Qty", "Selling ৳"]
        )
        self._low_table.setMaximumHeight(160)
        self._low_table.setMinimumHeight(100)
        cl.addWidget(self._low_table)

        # ── Recent Sales ───────────────────────────────────────────
        recent_title = QLabel("Recent Sales")
        recent_title.setObjectName("SectionTitle")
        cl.addWidget(recent_title)

        self._sales_table = self._make_table(
            ["Invoice", "Date", "Dealer", "Fertilizer", "Qty", "Total ৳", "Customer"]
        )
        self._sales_table.setMaximumHeight(200)
        self._sales_table.setMinimumHeight(120)
        cl.addWidget(self._sales_table)

        # ── Activity Log ───────────────────────────────────────────
        act_title = QLabel("Recent Activity")
        act_title.setObjectName("SectionTitle")
        cl.addWidget(act_title)

        self._act_table = self._make_table(["Time", "User Type", "User ID", "Activity"])
        self._act_table.setMaximumHeight(180)
        self._act_table.setMinimumHeight(100)
        cl.addWidget(self._act_table)

        cl.addStretch()

        self.refresh()

    def _make_table(self, headers) -> QTableWidget:
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        return t

    def refresh(self):
        # Stats
        all_ferts = FertilizerService.get_all()
        all_dealers = DealerService.get_all()
        total_sales = SaleService.get_total_sales_count()
        total_stock = StockService.total_stock()

        self._stat_fertilizers.set_value(str(len(all_ferts)))
        self._stat_dealers.set_value(str(len(all_dealers)))
        self._stat_sales.set_value(str(total_sales))
        self._stat_stock.set_value(f"{total_stock:,.0f}")

        # Low stock
        low = StockService.get_low_stock()
        self._low_table.setRowCount(0)
        for s in low:
            row = self._low_table.rowCount()
            self._low_table.insertRow(row)
            dealer_name = s.dealer.name if s.dealer else "N/A"
            fert_name = s.fertilizer.name if s.fertilizer else "N/A"
            self._low_table.setItem(row, 0, QTableWidgetItem(dealer_name))
            self._low_table.setItem(row, 1, QTableWidgetItem(fert_name))
            qty_item = QTableWidgetItem(f"{s.stock_quantity:.1f}")
            qty_item.setForeground(Qt.GlobalColor.red)
            self._low_table.setItem(row, 2, qty_item)
            self._low_table.setItem(row, 3, QTableWidgetItem(f"{s.selling_price:.2f}"))

        # Recent sales
        recent_sales = SaleService.get_recent(10)
        self._sales_table.setRowCount(0)
        for s in recent_sales:
            row = self._sales_table.rowCount()
            self._sales_table.insertRow(row)
            items = [
                s.invoice_no,
                format_date(s.sale_date),
                s.dealer.name if s.dealer else "",
                s.fertilizer.name if s.fertilizer else "",
                str(s.quantity),
                format_currency(s.total_price),
                s.customer_name or "",
            ]
            for col, val in enumerate(items):
                self._sales_table.setItem(row, col, QTableWidgetItem(val))

        # Activity log
        session = get_session()
        try:
            acts = ActivityRepository(session).get_recent(15)
            self._act_table.setRowCount(0)
            for a in acts:
                row = self._act_table.rowCount()
                self._act_table.insertRow(row)
                self._act_table.setItem(row, 0, QTableWidgetItem(format_date(a.created_at)))
                self._act_table.setItem(row, 1, QTableWidgetItem(a.user_type.title()))
                self._act_table.setItem(row, 2, QTableWidgetItem(str(a.user_id)))
                self._act_table.setItem(row, 3, QTableWidgetItem(a.activity))
        finally:
            session.close()
