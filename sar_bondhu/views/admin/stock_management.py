"""Admin Stock Management — only admin can set/adjust dealer stock."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QComboBox, QDoubleSpinBox,
    QDialogButtonBox, QMessageBox, QTabWidget
)
from PySide6.QtCore import Qt
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.auth.session import Session


# ─── Set/Assign Stock Dialog ──────────────────────────────────────────────────

class SetStockDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Assign / Update Stock")
        self.setMinimumWidth(500)
        self.setModal(True)
        
        # Initialize lists BEFORE building UI
        self._dealers = []
        self._fertilizers = []
        self._load_data()
        
        self._build_ui()

    def _load_data(self):
        """Load dealers and fertilizers from database."""
        try:
            self._dealers = DealerService.get_active()
            self._fertilizers = FertilizerService.get_all_active()
            print(f"[DEBUG] Loaded {len(self._dealers)} dealers")
            print(f"[DEBUG] Loaded {len(self._fertilizers)} fertilizers")
        except Exception as e:
            print(f"[ERROR] Failed to load data: {e}")
            import traceback
            traceback.print_exc()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        layout.addWidget(QLabel(
            "<b>Assign Stock to Dealer</b><br>"
            "<small>Select dealer, fertilizer, quantity, and price</small>",
            wordWrap=True
        ))

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Dealer dropdown
        self._dealer_cb = QComboBox()
        self._dealer_cb.setMinimumHeight(36)
        
        if self._dealers:
            for d in self._dealers:
                self._dealer_cb.addItem(f"{d.name} ({d.shop_name or 'N/A'})", d.id)
        else:
            self._dealer_cb.addItem("No active dealers available", None)

        # Fertilizer dropdown
        self._fert_cb = QComboBox()
        self._fert_cb.setMinimumHeight(36)
        
        if self._fertilizers:
            for f in self._fertilizers:
                self._fert_cb.addItem(f"{f.name}", f.id)
        else:
            self._fert_cb.addItem("No fertilizers available", None)

        self._quantity = QDoubleSpinBox()
        self._quantity.setRange(0, 999999)
        self._quantity.setDecimals(1)
        self._quantity.setSuffix(" bags")
        self._quantity.setMinimumHeight(36)

        self._selling_price = QDoubleSpinBox()
        self._selling_price.setRange(0, 99999)
        self._selling_price.setDecimals(2)
        self._selling_price.setPrefix("TK ")
        self._selling_price.setMinimumHeight(36)

        form.addRow("Dealer *", self._dealer_cb)
        form.addRow("Fertilizer *", self._fert_cb)
        form.addRow("Quantity *", self._quantity)
        form.addRow("Selling Price *", self._selling_price)
        layout.addLayout(form)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _validate(self):
        if not self._dealer_cb.currentData():
            QMessageBox.warning(self, "Validation", "Please select a dealer.")
            return
        if not self._fert_cb.currentData():
            QMessageBox.warning(self, "Validation", "Please select a fertilizer.")
            return
        if self._quantity.value() < 0:
            QMessageBox.warning(self, "Validation", "Quantity cannot be negative.")
            return
        if self._selling_price.value() < 0:
            QMessageBox.warning(self, "Validation", "Price cannot be negative.")
            return
        self.accept()

    def get_data(self):
        return {
            "dealer_id": self._dealer_cb.currentData(),
            "fertilizer_id": self._fert_cb.currentData(),
            "quantity": self._quantity.value(),
            "selling_price": self._selling_price.value(),
        }


# ─── Adjust Stock Dialog ──────────────────────────────────────────────────────

class AdjustStockDialog(QDialog):
    def __init__(self, stock, parent=None):
        super().__init__(parent)
        self._stock = stock
        dealer_name = stock.dealer.name if stock.dealer else "N/A"
        fert_name = stock.fertilizer.name if stock.fertilizer else "N/A"
        self.setWindowTitle(f"Adjust Stock — {dealer_name} / {fert_name}")
        self.setMinimumSize(380, 220)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        dealer_name = self._stock.dealer.name if self._stock.dealer else "N/A"
        fert_name = self._stock.fertilizer.name if self._stock.fertilizer else "N/A"

        layout.addWidget(QLabel(
            f"<b>Dealer:</b> {dealer_name}<br>"
            f"<b>Fertilizer:</b> {fert_name}<br>"
            f"<b>Current Stock:</b> {self._stock.stock_quantity:.1f} bags",
            wordWrap=True
        ))

        form = QFormLayout()
        self._delta = QDoubleSpinBox()
        self._delta.setRange(-999999, 999999)
        self._delta.setDecimals(1)
        self._delta.setSuffix(" bags")
        self._delta.setToolTip("Use negative value to decrease stock.")
        form.addRow("Adjustment (±):", self._delta)
        layout.addLayout(form)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def get_delta(self) -> float:
        return self._delta.value()


# ─── Main View ────────────────────────────────────────────────────────────────

class StockManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("Stock Management")
        title.setObjectName("PageTitle")
        assign_btn = QPushButton("+ Assign / Set Stock")
        assign_btn.setObjectName("PrimaryBtn")
        assign_btn.clicked.connect(self._set_stock)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(assign_btn)
        root.addLayout(header)

        # Tabs for different views
        self._tabs = QTabWidget()
        
        # Tab 1: All Stocks
        self._all_stocks_widget = QWidget()
        self._build_all_stocks_tab(self._all_stocks_widget)
        self._tabs.addTab(self._all_stocks_widget, "All Stocks")
        
        # Tab 2: By Dealer
        self._by_dealer_widget = QWidget()
        self._build_by_dealer_tab(self._by_dealer_widget)
        self._tabs.addTab(self._by_dealer_widget, "By Dealer")
        
        # Tab 3: By Fertilizer
        self._by_fertilizer_widget = QWidget()
        self._build_by_fertilizer_tab(self._by_fertilizer_widget)
        self._tabs.addTab(self._by_fertilizer_widget, "By Fertilizer")
        
        root.addWidget(self._tabs)

    def _build_all_stocks_tab(self, widget):
        """All stocks with dealer filter."""
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Filter
        filter_row = QHBoxLayout()
        self._dealer_filter = QComboBox()
        self._dealer_filter.addItem("All Dealers")
        self._dealer_filter.currentTextChanged.connect(self._refresh_all_stocks)
        filter_row.addWidget(QLabel("Filter by Dealer:"))
        filter_row.addWidget(self._dealer_filter)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Stock table
        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["Dealer", "Shop", "Fertilizer", "Stock Qty", "Selling ৳", "Updated", "Actions"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        layout.addWidget(self._table)

    def _build_by_dealer_tab(self, widget):
        """Dealer-centric view: Select dealer, see all their fertilizers."""
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Dealer selector
        filter_row = QHBoxLayout()
        self._dealer_filter_tab2 = QComboBox()
        self._dealer_filter_tab2.addItem("Select a Dealer...")
        self._dealer_filter_tab2.currentIndexChanged.connect(self._refresh_by_dealer)
        filter_row.addWidget(QLabel("Select Dealer:"))
        filter_row.addWidget(self._dealer_filter_tab2)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Stats for selected dealer
        self._dealer_stats = QLabel("Select a dealer to view stats")
        layout.addWidget(self._dealer_stats)

        # Fertilizers table
        self._table_by_dealer = QTableWidget(0, 6)
        self._table_by_dealer.setHorizontalHeaderLabels(
            ["Fertilizer", "Category", "Stock Qty", "Unit Price", "Selling ৳", "Actions"]
        )
        self._table_by_dealer.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table_by_dealer.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table_by_dealer.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table_by_dealer.setAlternatingRowColors(True)
        self._table_by_dealer.verticalHeader().setVisible(False)
        layout.addWidget(self._table_by_dealer)

    def _build_by_fertilizer_tab(self, widget):
        """Fertilizer-centric view: Select fertilizer, see all dealers."""
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Fertilizer selector
        filter_row = QHBoxLayout()
        self._fert_filter = QComboBox()
        self._fert_filter.addItem("Select a Fertilizer...")
        self._fert_filter.currentIndexChanged.connect(self._refresh_by_fertilizer)
        filter_row.addWidget(QLabel("Select Fertilizer:"))
        filter_row.addWidget(self._fert_filter)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Stats for selected fertilizer
        self._fert_stats = QLabel("Select a fertilizer to view stats")
        layout.addWidget(self._fert_stats)

        # Dealers table
        self._table_by_fert = QTableWidget(0, 6)
        self._table_by_fert.setHorizontalHeaderLabels(
            ["Dealer", "Shop", "District", "Stock Qty", "Selling ৳", "Actions"]
        )
        self._table_by_fert.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table_by_fert.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table_by_fert.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table_by_fert.setAlternatingRowColors(True)
        self._table_by_fert.verticalHeader().setVisible(False)
        layout.addWidget(self._table_by_fert)

    def refresh(self):
        """Refresh all tabs."""
        self._refresh_all_stocks()
        self._refresh_by_dealer()
        self._refresh_by_fertilizer()

    def _refresh_all_stocks(self):
        """Refresh 'All Stocks' tab."""
        # Reload dealer filter
        self._dealer_filter.blockSignals(True)
        current_dealer = self._dealer_filter.currentText()
        self._dealer_filter.clear()
        self._dealer_filter.addItem("All Dealers")
        dealers = DealerService.get_all()
        for d in dealers:
            self._dealer_filter.addItem(d.name, d.id)
        idx = self._dealer_filter.findText(current_dealer)
        if idx >= 0:
            self._dealer_filter.setCurrentIndex(idx)
        self._dealer_filter.blockSignals(False)

        # Load stocks via service layer
        stocks = StockService.get_all_stock_summary()

        # Apply filter
        dealer_name = self._dealer_filter.currentText()
        if dealer_name != "All Dealers":
            stocks = [s for s in stocks if s.dealer and s.dealer.name == dealer_name]

        self._table.setRowCount(0)
        if not stocks:
            # Show empty state
            self._table.setRowCount(1)
            empty = QTableWidgetItem("No stock records found")
            empty.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(0, 0, empty)
            self._table.setSpan(0, 0, 1, 7)
            self._table.resizeRowsToContents()
            return
        for s in stocks:
            row = self._table.rowCount()
            self._table.insertRow(row)
            dealer = s.dealer
            fert = s.fertilizer

            self._table.setItem(row, 0, QTableWidgetItem(dealer.name if dealer else ""))
            self._table.setItem(row, 1, QTableWidgetItem(dealer.shop_name if dealer else ""))
            self._table.setItem(row, 2, QTableWidgetItem(fert.name if fert else ""))
            qty_item = QTableWidgetItem(f"{s.stock_quantity:.1f}")
            if s.stock_quantity <= 10:
                qty_item.setForeground(Qt.GlobalColor.red)
            elif s.stock_quantity <= 30:
                qty_item.setForeground(Qt.GlobalColor.darkYellow)
            self._table.setItem(row, 3, qty_item)
            self._table.setItem(row, 4, QTableWidgetItem(f"৳ {s.selling_price:,.2f}"))
            self._table.setItem(
                row, 5,
                QTableWidgetItem(s.updated_at.strftime("%d/%m/%Y") if s.updated_at else "")
            )

            # Adjust button
            aw = QWidget()
            al = QHBoxLayout(aw)
            al.setContentsMargins(4, 2, 4, 2)
            adjust_btn = QPushButton("Adjust")
            adjust_btn.setObjectName("SecondaryBtn")
            adjust_btn.setFixedWidth(65)
            adjust_btn.clicked.connect(lambda _, stock=s: self._adjust_stock(stock))
            al.addWidget(adjust_btn)
            self._table.setCellWidget(row, 6, aw)

        self._table.resizeRowsToContents()

    def _refresh_by_dealer(self):
        """Refresh 'By Dealer' tab."""
        # Reload dealer filter
        self._dealer_filter_tab2.blockSignals(True)
        current_id = self._dealer_filter_tab2.currentData()
        self._dealer_filter_tab2.clear()
        self._dealer_filter_tab2.addItem("Select a Dealer...")
        dealers = DealerService.get_all()
        for d in dealers:
            self._dealer_filter_tab2.addItem(d.name, d.id)
        if current_id:
            idx = self._dealer_filter_tab2.findData(current_id)
            if idx >= 0:
                self._dealer_filter_tab2.setCurrentIndex(idx)
        self._dealer_filter_tab2.blockSignals(False)

        # Get selected dealer
        dealer_id = self._dealer_filter_tab2.currentData()
        if not dealer_id:
            self._dealer_stats.setText("Select a dealer to view stats")
            self._table_by_dealer.setRowCount(0)
            return

        stocks = StockService.get_dealer_stock(dealer_id)
        dealer = DealerService.get_by_id(dealer_id)

        # Update stats
        total_qty = sum(s.stock_quantity for s in stocks)
        self._dealer_stats.setText(
            f"<b>{dealer.name}</b> | Shop: {dealer.shop_name} | "
            f"District: {dealer.district} | Total Stock: {total_qty:.1f} bags"
        )

        # Populate table
        self._table_by_dealer.setRowCount(0)
        if not stocks:
            self._table_by_dealer.setRowCount(1)
            empty = QTableWidgetItem("No stock found for this dealer")
            empty.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table_by_dealer.setItem(0, 0, empty)
            self._table_by_dealer.setSpan(0, 0, 1, 6)
            return
        for s in stocks:
            row = self._table_by_dealer.rowCount()
            self._table_by_dealer.insertRow(row)
            fert = s.fertilizer

            self._table_by_dealer.setItem(row, 0, QTableWidgetItem(fert.name if fert else ""))
            self._table_by_dealer.setItem(row, 1, QTableWidgetItem(fert.category if fert else ""))
            qty_item = QTableWidgetItem(f"{s.stock_quantity:.1f}")
            if s.stock_quantity <= 10:
                qty_item.setForeground(Qt.GlobalColor.red)
            elif s.stock_quantity <= 30:
                qty_item.setForeground(Qt.GlobalColor.darkYellow)
            self._table_by_dealer.setItem(row, 2, qty_item)
            self._table_by_dealer.setItem(row, 3, QTableWidgetItem(f"৳ {fert.unit_price:,.2f}"))
            self._table_by_dealer.setItem(row, 4, QTableWidgetItem(f"৳ {s.selling_price:,.2f}"))

            # Adjust button
            aw = QWidget()
            al = QHBoxLayout(aw)
            al.setContentsMargins(4, 2, 4, 2)
            adjust_btn = QPushButton("Adjust")
            adjust_btn.setObjectName("SecondaryBtn")
            adjust_btn.setFixedWidth(65)
            adjust_btn.clicked.connect(lambda _, stock=s: self._adjust_stock(stock))
            al.addWidget(adjust_btn)
            self._table_by_dealer.setCellWidget(row, 5, aw)

        self._table_by_dealer.resizeRowsToContents()

    def _refresh_by_fertilizer(self):
        """Refresh 'By Fertilizer' tab."""
        # Reload fertilizer filter
        self._fert_filter.blockSignals(True)
        current_id = self._fert_filter.currentData()
        self._fert_filter.clear()
        self._fert_filter.addItem("Select a Fertilizer...")
        fertilizers = FertilizerService.get_all_active()
        for f in fertilizers:
            self._fert_filter.addItem(f"{f.name} ({f.category})", f.id)
        if current_id:
            idx = self._fert_filter.findData(current_id)
            if idx >= 0:
                self._fert_filter.setCurrentIndex(idx)
        self._fert_filter.blockSignals(False)

        # Get selected fertilizer
        fert_id = self._fert_filter.currentData()
        if not fert_id:
            self._fert_stats.setText("Select a fertilizer to view stats")
            self._table_by_fert.setRowCount(0)
            return

        stocks = StockService.get_dealers_for_fertilizer(fert_id)
        fertilizer = FertilizerService.get_by_id(fert_id)

        # Update stats
        total_qty = sum(s.stock_quantity for s in stocks)
        total_dealers = len(stocks)
        price_range = (
            f"৳ {min(s.selling_price for s in stocks):.2f} - "
            f"৳ {max(s.selling_price for s in stocks):.2f}"
            if stocks else "N/A"
        )
        self._fert_stats.setText(
            f"<b>{fertilizer.name}</b> | Category: {fertilizer.category} | "
            f"Unit Price: ৳ {fertilizer.unit_price:.2f} | "
            f"Dealers: {total_dealers} | Total Stock: {total_qty:.1f} bags | "
            f"Price Range: {price_range}"
        )

        # Populate table
        self._table_by_fert.setRowCount(0)
        if not stocks:
            self._table_by_fert.setRowCount(1)
            empty = QTableWidgetItem("No dealers have stock for this fertilizer")
            empty.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table_by_fert.setItem(0, 0, empty)
            self._table_by_fert.setSpan(0, 0, 1, 6)
            return
        for s in stocks:
            row = self._table_by_fert.rowCount()
            self._table_by_fert.insertRow(row)
            dealer = s.dealer

            self._table_by_fert.setItem(row, 0, QTableWidgetItem(dealer.name if dealer else ""))
            self._table_by_fert.setItem(row, 1, QTableWidgetItem(dealer.shop_name if dealer else ""))
            self._table_by_fert.setItem(row, 2, QTableWidgetItem(dealer.district if dealer else ""))
            qty_item = QTableWidgetItem(f"{s.stock_quantity:.1f}")
            if s.stock_quantity <= 10:
                qty_item.setForeground(Qt.GlobalColor.red)
            elif s.stock_quantity <= 30:
                qty_item.setForeground(Qt.GlobalColor.darkYellow)
            self._table_by_fert.setItem(row, 3, qty_item)
            self._table_by_fert.setItem(row, 4, QTableWidgetItem(f"৳ {s.selling_price:,.2f}"))

            # Adjust button
            aw = QWidget()
            al = QHBoxLayout(aw)
            al.setContentsMargins(4, 2, 4, 2)
            adjust_btn = QPushButton("Adjust")
            adjust_btn.setObjectName("SecondaryBtn")
            adjust_btn.setFixedWidth(65)
            adjust_btn.clicked.connect(lambda _, stock=s: self._adjust_stock(stock))
            al.addWidget(adjust_btn)
            self._table_by_fert.setCellWidget(row, 5, aw)

        self._table_by_fert.resizeRowsToContents()

    def _set_stock(self):
        dlg = SetStockDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if not data["dealer_id"] or not data["fertilizer_id"]:
                QMessageBox.warning(self, "Validation", "Please select both dealer and fertilizer.")
                return
            try:
                StockService.set_stock(
                    admin_id=Session.user_id(),
                    dealer_id=data["dealer_id"],
                    fertilizer_id=data["fertilizer_id"],
                    quantity=data["quantity"],
                    selling_price=data["selling_price"],
                )
                QMessageBox.information(self, "Success", "Stock assigned/updated successfully.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to set stock:\n{str(e)}")

    def _adjust_stock(self, stock):
        dlg = AdjustStockDialog(stock, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            delta = dlg.get_delta()
            if delta == 0:
                QMessageBox.information(self, "No Change", "Adjustment value is zero.")
                return
            try:
                StockService.adjust_stock(
                    admin_id=Session.user_id(),
                    dealer_id=stock.dealer_id,
                    fertilizer_id=stock.fertilizer_id,
                    delta=delta,
                )
                QMessageBox.information(self, "Success",
                                         f"Stock adjusted by {delta:+.1f} bags.")
                self.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Validation Error", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to adjust stock:\n{str(e)}")
