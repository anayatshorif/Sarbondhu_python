"""Dealer Sales View — create new sales and auto-deduct stock."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QDoubleSpinBox, QLineEdit,
    QFrame, QMessageBox, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from sar_bondhu.services.sale_service import SaleService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.auth.session import Session
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, LIGHT_GRAY


class SalesView(QWidget):
    sale_completed = Signal()   # notify dashboard to refresh

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(12)

        title = QLabel("Create New Sale")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        # Sale form card
        form_card = QFrame()
        form_card.setObjectName("Card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(16, 14, 16, 16)
        form_layout.setSpacing(10)

        form_title = QLabel("Sale Details")
        form_title.setObjectName("SectionTitle")
        form_layout.addWidget(form_title)

        # Fertilizer selector
        fert_row = QHBoxLayout()
        fert_row.setSpacing(8)
        fert_row.addWidget(QLabel("Fertilizer:"))
        self._fert_cb = QComboBox()
        self._fert_cb.setMinimumHeight(32)
        self._fert_cb.setMaximumWidth(300)
        self._fert_cb.currentIndexChanged.connect(self._on_fert_changed)
        fert_row.addWidget(self._fert_cb)
        fert_row.addStretch()
        form_layout.addLayout(fert_row)

        # Stock info
        self._stock_lbl = QLabel("Available Stock: —")
        self._stock_lbl.setStyleSheet(f"color: {GREEN_PRIMARY}; font-weight: bold; font-size: 11px;")
        form_layout.addWidget(self._stock_lbl)

        # Price info
        self._price_lbl = QLabel("Selling Price: —")
        self._price_lbl.setStyleSheet("color: #424242; font-size: 11px;")
        form_layout.addWidget(self._price_lbl)

        # Quantity
        qty_row = QHBoxLayout()
        qty_row.setSpacing(8)
        qty_row.addWidget(QLabel("Quantity (bags):"))
        self._qty = QDoubleSpinBox()
        self._qty.setMinimum(0.1)
        self._qty.setMaximum(999999)
        self._qty.setDecimals(1)
        self._qty.setValue(1.0)
        self._qty.setFixedWidth(120)
        self._qty.setMinimumHeight(32)
        self._qty.valueChanged.connect(self._update_total)
        qty_row.addWidget(self._qty)
        qty_row.addStretch()
        form_layout.addLayout(qty_row)

        # Total
        self._total_lbl = QLabel("Total: ৳ 0.00")
        self._total_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {GREEN_DARK};"
        )
        form_layout.addWidget(self._total_lbl)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #E0E0E0;")
        form_layout.addWidget(sep)

        # Customer info (optional)
        customer_title = QLabel("Customer Info (Optional)")
        customer_title.setStyleSheet("color: #757575; font-size: 10px; font-weight: 600;")
        form_layout.addWidget(customer_title)

        cust_row = QHBoxLayout()
        cust_row.setSpacing(8)
        self._cust_name = QLineEdit()
        self._cust_name.setPlaceholderText("Customer Name")
        self._cust_name.setMinimumHeight(32)
        self._cust_phone = QLineEdit()
        self._cust_phone.setPlaceholderText("Customer Phone")
        self._cust_phone.setMinimumHeight(32)
        cust_row.addWidget(self._cust_name)
        cust_row.addWidget(self._cust_phone)
        form_layout.addLayout(cust_row)

        # Complete Sale button
        self._sale_btn = QPushButton("✔  Complete Sale")
        self._sale_btn.setObjectName("PrimaryBtn")
        self._sale_btn.setMinimumHeight(36)
        self._sale_btn.setFixedWidth(160)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(self._sale_btn)
        self._sale_btn.clicked.connect(self._complete_sale)
        form_layout.addLayout(btn_row)

        root.addWidget(form_card)
        root.addStretch()

    def refresh(self):
        """Reload fertilizer list from dealer's stock."""
        dealer_id = Session.user_id()
        if not dealer_id:
            return
        stocks = StockService.get_dealer_stock(dealer_id)
        self._stocks = {s.fertilizer_id: s for s in stocks if s.stock_quantity > 0}

        self._fert_cb.blockSignals(True)
        self._fert_cb.clear()
        for fid, stock in self._stocks.items():
            fert = stock.fertilizer
            if fert:
                self._fert_cb.addItem(
                    f"{fert.name}  ({stock.stock_quantity:.1f} bags)", fid
                )
        self._fert_cb.blockSignals(False)
        self._on_fert_changed(0)

    def _on_fert_changed(self, _idx):
        fid = self._fert_cb.currentData()
        if fid and fid in self._stocks:
            stock = self._stocks[fid]
            self._stock_lbl.setText(f"Available Stock: {stock.stock_quantity:.1f} bags")
            self._price_lbl.setText(f"Selling Price: ৳ {stock.selling_price:.2f} / bag")
            self._qty.setMaximum(stock.stock_quantity)
        else:
            self._stock_lbl.setText("Available Stock: —")
            self._price_lbl.setText("Selling Price: —")
        self._update_total()

    def _update_total(self):
        fid = self._fert_cb.currentData()
        if fid and fid in self._stocks:
            price = self._stocks[fid].selling_price
            total = price * self._qty.value()
            self._total_lbl.setText(f"Total: ৳ {total:,.2f}")
        else:
            self._total_lbl.setText("Total: ৳ 0.00")

    def _complete_sale(self):
        fid = self._fert_cb.currentData()
        if not fid:
            QMessageBox.warning(self, "No Fertilizer", "Please select a fertilizer.")
            return

        qty = self._qty.value()
        customer_name = self._cust_name.text().strip() or None
        customer_phone = self._cust_phone.text().strip() or None

        try:
            sale = SaleService.create_sale(
                dealer_id=Session.user_id(),
                fertilizer_id=fid,
                quantity=qty,
                customer_name=customer_name,
                customer_phone=customer_phone,
            )
            QMessageBox.information(
                self, "Sale Completed",
                f"Sale recorded successfully!\n\n"
                f"Invoice: {sale.invoice_no}\n"
                f"Quantity: {sale.quantity:.1f} bags\n"
                f"Total: ৳ {sale.total_price:,.2f}"
            )
            self._cust_name.clear()
            self._cust_phone.clear()
            self._qty.setValue(1.0)
            self.refresh()
            self.sale_completed.emit()
        except ValueError as e:
            QMessageBox.warning(self, "Sale Failed", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unexpected error:\n{e}")
