"""Admin Reports View — generate and export sales/stock/dealer reports."""
import os
from datetime import datetime, date
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDateEdit, QComboBox, QMessageBox, QFileDialog,
    QTabWidget, QGroupBox, QFormLayout, QDoubleSpinBox
)
from PySide6.QtCore import Qt, QDate
from sar_bondhu.services.sale_service import SaleService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.stock_repository import StockRepository
from sar_bondhu.utils.helpers import format_date, format_currency


class ReportsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_sales = []
        self._current_stocks = []
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        title = QLabel("Reports & Analytics")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._build_sales_tab(), "Sales Report")
        tabs.addTab(self._build_stock_tab(), "Stock Report")
        tabs.addTab(self._build_dealer_tab(), "Dealer Report")
        tabs.addTab(self._build_low_stock_tab(), "Low Stock Report")
        root.addWidget(tabs)

    # ── Sales Tab ─────────────────────────────────────────────────────────────

    def _build_sales_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Filters
        filter_group = QGroupBox("Filter")
        fg = QHBoxLayout(filter_group)
        fg.setSpacing(12)

        fg.addWidget(QLabel("From:"))
        self._date_from = QDateEdit(QDate.currentDate().addMonths(-1))
        self._date_from.setCalendarPopup(True)
        self._date_from.setDisplayFormat("dd/MM/yyyy")
        fg.addWidget(self._date_from)

        fg.addWidget(QLabel("To:"))
        self._date_to = QDateEdit(QDate.currentDate())
        self._date_to.setCalendarPopup(True)
        self._date_to.setDisplayFormat("dd/MM/yyyy")
        fg.addWidget(self._date_to)

        fg.addWidget(QLabel("Dealer:"))
        self._sales_dealer_cb = QComboBox()
        self._sales_dealer_cb.addItem("All Dealers", None)
        for d in DealerService.get_all():
            self._sales_dealer_cb.addItem(d.name, d.id)
        fg.addWidget(self._sales_dealer_cb)

        load_btn = QPushButton("Load")
        load_btn.setObjectName("PrimaryBtn")
        load_btn.clicked.connect(self._load_sales)
        fg.addWidget(load_btn)
        fg.addStretch()

        layout.addWidget(filter_group)

        # Summary label
        self._sales_summary = QLabel("")
        self._sales_summary.setObjectName("SectionTitle")
        layout.addWidget(self._sales_summary)

        # Table
        self._sales_table = self._make_table(
            ["Invoice", "Date", "Dealer", "Fertilizer", "Qty", "Unit ৳", "Total ৳", "Customer"]
        )
        layout.addWidget(self._sales_table)

        # Export buttons
        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("Export PDF")
        pdf_btn.setObjectName("PrimaryBtn")
        pdf_btn.clicked.connect(lambda: self._export_sales("pdf"))
        csv_btn = QPushButton("Export CSV")
        csv_btn.setObjectName("SecondaryBtn")
        csv_btn.clicked.connect(lambda: self._export_sales("csv"))
        export_row.addWidget(pdf_btn)
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)

        return w

    def _load_sales(self):
        from_date = self._date_from.date().toPython()
        to_date = self._date_to.date().toPython()
        start = datetime.combine(from_date, datetime.min.time())
        end = datetime.combine(to_date, datetime.max.time())
        dealer_id = self._sales_dealer_cb.currentData()

        sales = SaleService.get_by_date_range(start, end, dealer_id)
        self._current_sales = sales

        self._sales_table.setRowCount(0)
        total = 0.0
        for s in sales:
            row = self._sales_table.rowCount()
            self._sales_table.insertRow(row)
            dealer_name = s.dealer.name if s.dealer else ""
            fert_name = s.fertilizer.name if s.fertilizer else ""
            items = [
                s.invoice_no, format_date(s.sale_date), dealer_name, fert_name,
                f"{s.quantity:.1f}", f"৳ {s.unit_price:.2f}",
                format_currency(s.total_price), s.customer_name or ""
            ]
            for col, val in enumerate(items):
                self._sales_table.setItem(row, col, QTableWidgetItem(val))
            total += s.total_price

        self._sales_summary.setText(
            f"Records: {len(sales)}   |   Total Revenue: {format_currency(total)}"
        )

    def _export_sales(self, fmt: str):
        if not self._current_sales:
            QMessageBox.warning(self, "No Data", "Load sales data first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Report",
            f"sales_report_{date.today()}.{fmt}",
            f"{fmt.upper()} Files (*.{fmt})"
        )
        if not path:
            return
        try:
            if fmt == "pdf":
                from sar_bondhu.reports.pdf_report import generate_sales_report
                generate_sales_report(self._current_sales, path)
            else:
                from sar_bondhu.reports.csv_report import export_sales_csv
                export_sales_csv(self._current_sales, path)
            QMessageBox.information(self, "Exported", f"Report saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed:\n{e}")

    # ── Stock Tab ─────────────────────────────────────────────────────────────

    def _build_stock_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        load_btn = QPushButton("Load All Stock")
        load_btn.setObjectName("PrimaryBtn")
        load_btn.clicked.connect(self._load_stock)
        layout.addWidget(load_btn)

        self._stock_table = self._make_table(
            ["Dealer", "Shop", "District", "Fertilizer", "Qty", "Selling ৳", "Updated"]
        )
        layout.addWidget(self._stock_table)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("Export PDF")
        pdf_btn.setObjectName("PrimaryBtn")
        pdf_btn.clicked.connect(lambda: self._export_stock("pdf"))
        csv_btn = QPushButton("Export CSV")
        csv_btn.setObjectName("SecondaryBtn")
        csv_btn.clicked.connect(lambda: self._export_stock("csv"))
        export_row.addWidget(pdf_btn)
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)
        return w

    def _load_stock(self):
        session = get_session()
        try:
            stocks = StockRepository(session).get_all_stock_summary()
            self._current_stocks = stocks
        finally:
            session.close()

        self._stock_table.setRowCount(0)
        for s in self._current_stocks:
            row = self._stock_table.rowCount()
            self._stock_table.insertRow(row)
            d = s.dealer
            f = s.fertilizer
            items = [
                d.name if d else "", d.shop_name if d else "",
                d.district if d else "", f.name if f else "",
                f"{s.stock_quantity:.1f}", f"৳ {s.selling_price:.2f}",
                s.updated_at.strftime("%d/%m/%Y") if s.updated_at else ""
            ]
            for col, val in enumerate(items):
                self._stock_table.setItem(row, col, QTableWidgetItem(val))

    def _export_stock(self, fmt: str):
        if not self._current_stocks:
            QMessageBox.warning(self, "No Data", "Load stock data first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Stock Report",
            f"stock_report_{date.today()}.{fmt}",
            f"{fmt.upper()} Files (*.{fmt})"
        )
        if not path:
            return
        try:
            if fmt == "pdf":
                from sar_bondhu.reports.pdf_report import generate_stock_report
                generate_stock_report(self._current_stocks, path)
            else:
                from sar_bondhu.reports.csv_report import export_stock_csv
                export_stock_csv(self._current_stocks, path)
            QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed:\n{e}")

    # ── Dealer Tab ────────────────────────────────────────────────────────────

    def _build_dealer_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        load_btn = QPushButton("Load Dealers")
        load_btn.setObjectName("PrimaryBtn")
        load_btn.clicked.connect(self._load_dealers)
        layout.addWidget(load_btn)

        self._dealer_table = self._make_table(
            ["ID", "Name", "Shop", "District", "Upazila", "Phone", "Status"]
        )
        layout.addWidget(self._dealer_table)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("Export PDF")
        pdf_btn.setObjectName("PrimaryBtn")
        pdf_btn.clicked.connect(lambda: self._export_dealers("pdf"))
        csv_btn = QPushButton("Export CSV")
        csv_btn.setObjectName("SecondaryBtn")
        csv_btn.clicked.connect(lambda: self._export_dealers("csv"))
        export_row.addWidget(pdf_btn)
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)
        return w

    def _load_dealers(self):
        self._all_dealers = DealerService.get_all()
        self._dealer_table.setRowCount(0)
        for d in self._all_dealers:
            row = self._dealer_table.rowCount()
            self._dealer_table.insertRow(row)
            items = [str(d.id), d.name, d.shop_name or "",
                     d.district or "", d.upazila or "",
                     d.phone or "", "Active" if d.status else "Inactive"]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if col == 6:
                    item.setForeground(
                        Qt.GlobalColor.darkGreen if d.status else Qt.GlobalColor.red
                    )
                self._dealer_table.setItem(row, col, item)

    def _export_dealers(self, fmt: str):
        if not hasattr(self, "_all_dealers") or not self._all_dealers:
            QMessageBox.warning(self, "No Data", "Load dealer data first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Dealer Report",
            f"dealer_report_{date.today()}.{fmt}",
            f"{fmt.upper()} Files (*.{fmt})"
        )
        if not path:
            return
        try:
            if fmt == "pdf":
                from sar_bondhu.reports.pdf_report import generate_dealer_report
                generate_dealer_report(self._all_dealers, path)
            else:
                from sar_bondhu.reports.csv_report import export_dealers_csv
                export_dealers_csv(self._all_dealers, path)
            QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed:\n{e}")

    # ── Low Stock Tab ─────────────────────────────────────────────────────────

    def _build_low_stock_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        threshold_row = QHBoxLayout()
        threshold_row.addWidget(QLabel("Threshold (bags):"))
        self._threshold = QDoubleSpinBox()
        self._threshold.setRange(1, 500)
        self._threshold.setValue(10)
        threshold_row.addWidget(self._threshold)
        load_btn = QPushButton("Load")
        load_btn.setObjectName("PrimaryBtn")
        load_btn.clicked.connect(self._load_low_stock)
        threshold_row.addWidget(load_btn)
        threshold_row.addStretch()
        layout.addLayout(threshold_row)

        self._low_stock_table = self._make_table(
            ["Dealer", "Fertilizer", "Remaining Qty", "Selling ৳"]
        )
        layout.addWidget(self._low_stock_table)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("Export PDF")
        pdf_btn.setObjectName("PrimaryBtn")
        pdf_btn.clicked.connect(self._export_low_stock)
        export_row.addWidget(pdf_btn)
        layout.addLayout(export_row)
        return w

    def _load_low_stock(self):
        threshold = self._threshold.value()
        self._low_stocks = StockService.get_low_stock(threshold)
        self._low_stock_table.setRowCount(0)
        for s in self._low_stocks:
            row = self._low_stock_table.rowCount()
            self._low_stock_table.insertRow(row)
            items = [
                s.dealer.name if s.dealer else "",
                s.fertilizer.name if s.fertilizer else "",
                f"{s.stock_quantity:.1f}",
                f"৳ {s.selling_price:.2f}"
            ]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if col == 2:
                    item.setForeground(Qt.GlobalColor.red)
                self._low_stock_table.setItem(row, col, item)

    def _export_low_stock(self):
        if not hasattr(self, "_low_stocks") or not self._low_stocks:
            QMessageBox.warning(self, "No Data", "Load low stock data first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Low Stock Report",
            f"low_stock_{date.today()}.pdf", "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            from sar_bondhu.reports.pdf_report import generate_low_stock_report
            generate_low_stock_report(self._low_stocks, path, self._threshold.value())
            QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed:\n{e}")

    def _make_table(self, headers) -> QTableWidget:
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        return t
