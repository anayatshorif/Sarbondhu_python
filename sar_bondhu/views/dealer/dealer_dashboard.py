"""Dealer Dashboard — stock summary, today's sales, monthly stats."""
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame
)
from PySide6.QtCore import Qt
from sar_bondhu.widgets.stat_card import StatCard
from sar_bondhu.services.sale_service import SaleService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.auth.session import Session
from sar_bondhu.utils.helpers import format_date, format_currency


class DealerDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(18)

        # Header
        title = QLabel("Dealer Dashboard")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        welcome = QLabel(f"Welcome, {Session.user_name() or 'Dealer'}")
        welcome.setObjectName("SectionTitle")
        root.addWidget(welcome)

        # Stats row
        self._stat_stock = StatCard("Stock Items", "0")
        self._stat_today = StatCard("Today's Sales", "0", accent_color="#1565C0")
        self._stat_month = StatCard("Monthly Sales", "0", accent_color="#6A1B9A")
        self._stat_revenue = StatCard("Monthly Revenue", "৳0", accent_color="#E65100")

        stats = QHBoxLayout()
        stats.setSpacing(14)
        for card in [self._stat_stock, self._stat_today, self._stat_month, self._stat_revenue]:
            card.setMinimumWidth(140)
            card.setMaximumWidth(200)
            stats.addWidget(card)
        root.addLayout(stats)

        # Current Stock
        stock_title = QLabel("Current Stock Summary")
        stock_title.setObjectName("SectionTitle")
        root.addWidget(stock_title)

        self._stock_table = self._make_table(["Fertilizer", "Category", "In Stock", "Selling ৳"])
        self._stock_table.setMaximumHeight(180)
        root.addWidget(self._stock_table)

        # Recent sales
        recent_title = QLabel("Recent Sales")
        recent_title.setObjectName("SectionTitle")
        root.addWidget(recent_title)

        self._recent_table = self._make_table(
            ["Invoice", "Date", "Fertilizer", "Qty", "Total ৳", "Customer"]
        )
        self._recent_table.setMaximumHeight(200)
        root.addWidget(self._recent_table)

        root.addStretch()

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
        dealer_id = Session.user_id()
        if not dealer_id:
            return

        # Stock
        stocks = StockService.get_dealer_stock(dealer_id)
        active_stocks = [s for s in stocks if s.stock_quantity > 0]
        self._stat_stock.set_value(str(len(active_stocks)))

        self._stock_table.setRowCount(0)
        for s in stocks:
            if s.stock_quantity <= 0:
                continue
            row = self._stock_table.rowCount()
            self._stock_table.insertRow(row)
            fert = s.fertilizer
            self._stock_table.setItem(row, 0, QTableWidgetItem(fert.name if fert else ""))
            self._stock_table.setItem(row, 1, QTableWidgetItem(fert.category if fert else ""))
            qty_item = QTableWidgetItem(f"{s.stock_quantity:.1f} bags")
            if s.stock_quantity <= 10:
                qty_item.setForeground(Qt.GlobalColor.red)
            self._stock_table.setItem(row, 2, qty_item)
            self._stock_table.setItem(row, 3, QTableWidgetItem(f"৳ {s.selling_price:.2f}"))

        # Today sales
        today = SaleService.get_today_sales(dealer_id)
        self._stat_today.set_value(str(len(today)))

        # Monthly sales
        now = datetime.now()
        monthly = SaleService.get_monthly_sales(now.year, now.month, dealer_id)
        monthly_revenue = sum(s.total_price for s in monthly)
        self._stat_month.set_value(str(len(monthly)))
        self._stat_revenue.set_value(format_currency(monthly_revenue))

        # Recent sales table
        recent = SaleService.get_dealer_sales(dealer_id)[:10]
        self._recent_table.setRowCount(0)
        for s in recent:
            row = self._recent_table.rowCount()
            self._recent_table.insertRow(row)
            items = [
                s.invoice_no, format_date(s.sale_date),
                s.fertilizer.name if s.fertilizer else "",
                f"{s.quantity:.1f}", format_currency(s.total_price),
                s.customer_name or ""
            ]
            for col, val in enumerate(items):
                self._recent_table.setItem(row, col, QTableWidgetItem(val))
