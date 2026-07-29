"""
Fertilizer detail view — shows full info plus dealers with stock.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QGridLayout,
    QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.utils.helpers import crops_list, format_currency
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, WHITE, LIGHT_GRAY, GRAY


class FertilizerDetailView(QWidget):
    back_requested = Signal()

    def __init__(self, fertilizer_id: int, parent=None):
        super().__init__(parent)
        self._fert_id = fertilizer_id
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(0)

        # Back button
        back_btn = QPushButton("← Back to Catalog")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.setFixedWidth(160)
        back_btn.clicked.connect(self.back_requested.emit)
        root.addWidget(back_btn)
        root.addSpacing(14)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._content = QWidget()
        self._content_layout = QVBoxLayout(self._content)
        self._content_layout.setSpacing(20)
        self._content_layout.setContentsMargins(0, 0, 12, 0)
        scroll.setWidget(self._content)
        root.addWidget(scroll)

    def _load_data(self):
        f = FertilizerService.get_by_id(self._fert_id)
        if not f:
            self._content_layout.addWidget(QLabel("Fertilizer not found."))
            return
        self._render_fertilizer(f)
        self._render_dealers(self._fert_id)

    def _render_fertilizer(self, f):
        cl = self._content_layout

        # Title card
        title_card = QFrame()
        title_card.setObjectName("Card")
        tc_layout = QVBoxLayout(title_card)
        tc_layout.setContentsMargins(24, 20, 24, 20)
        tc_layout.setSpacing(8)

        # Header row
        hrow = QHBoxLayout()
        name_lbl = QLabel(f.name)
        name_lbl.setStyleSheet(
            f"font-size: 22px; font-weight: bold; color: {GREEN_DARK};"
        )
        cat_badge = QLabel(f.category)
        cat_badge.setStyleSheet(
            f"background-color: {GREEN_PRIMARY}; color: white; border-radius: 4px; "
            f"padding: 4px 12px; font-size: 12px; font-weight: bold;"
        )
        hrow.addWidget(name_lbl)
        hrow.addStretch()
        hrow.addWidget(cat_badge)
        tc_layout.addLayout(hrow)

        # Grid of key info
        grid = QGridLayout()
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(8)

        def add_info(label, value, row, col):
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #757575; font-size: 12px; font-weight: 600;")
            val = QLabel(str(value) if value else "N/A")
            val.setStyleSheet(f"font-size: 13px; color: {GREEN_DARK};")
            val.setWordWrap(True)
            grid.addWidget(lbl, row * 2, col)
            grid.addWidget(val, row * 2 + 1, col)

        add_info("NPK Ratio", f.npk_ratio, 0, 0)
        add_info("Unit Price", format_currency(f.unit_price) + " / kg", 0, 1)
        add_info("Status", "Active" if f.status else "Inactive", 0, 2)
        tc_layout.addLayout(grid)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {GRAY};")
        tc_layout.addWidget(sep)

        # Description
        if f.description:
            tc_layout.addWidget(self._section("Description", f.description))
        if f.usage:
            tc_layout.addWidget(self._section("Usage Instructions", f.usage))

        # Recommended crops
        crops = crops_list(f.recommended_crops or "")
        if crops:
            crop_label = QLabel("Suitable Crops")
            crop_label.setStyleSheet("color: #757575; font-size: 12px; font-weight: 600;")
            tc_layout.addWidget(crop_label)
            crop_row = QHBoxLayout()
            for crop in crops:
                badge = QLabel(crop)
                badge.setStyleSheet(
                    "background-color: #E8F5E9; color: #2E7D32; border-radius: 4px; "
                    "padding: 3px 10px; font-size: 12px; border: 1px solid #A5D6A7;"
                )
                crop_row.addWidget(badge)
            crop_row.addStretch()
            tc_layout.addLayout(crop_row)

        cl.addWidget(title_card)

    def _section(self, title: str, text: str) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        t = QLabel(title)
        t.setStyleSheet("color: #757575; font-size: 12px; font-weight: 600;")
        v = QLabel(text)
        v.setWordWrap(True)
        v.setStyleSheet("font-size: 13px;")
        lay.addWidget(t)
        lay.addWidget(v)
        return w

    def _render_dealers(self, fertilizer_id: int):
        cl = self._content_layout

        section_title = QLabel("🏪 Available Dealers")
        section_title.setObjectName("SectionTitle")
        cl.addWidget(section_title)

        stocks = StockService.get_dealers_for_fertilizer(fertilizer_id)

        if not stocks:
            no_dealer = QLabel("No dealers currently have stock for this fertilizer.")
            no_dealer.setObjectName("Muted")
            cl.addWidget(no_dealer)
            return

        for stock in stocks:
            dealer = stock.dealer
            if not dealer or not dealer.status:
                continue
            card = self._dealer_card(dealer, stock)
            cl.addWidget(card)

        cl.addStretch()

    def _dealer_card(self, dealer, stock) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QHBoxLayout(card)
        lay.setContentsMargins(20, 14, 20, 14)
        lay.setSpacing(20)

        # Info block
        info = QVBoxLayout()
        name_lbl = QLabel(dealer.shop_name or dealer.name)
        name_lbl.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {GREEN_DARK};"
        )
        owner_lbl = QLabel(f"Owner: {dealer.name}")
        owner_lbl.setStyleSheet("color: #616161; font-size: 12px;")
        loc_lbl = QLabel(f"📍 {dealer.upazila or ''}, {dealer.district or ''}")
        loc_lbl.setStyleSheet("color: #757575; font-size: 12px;")
        phone_lbl = QLabel(f"📞 {dealer.phone or 'N/A'}")
        phone_lbl.setStyleSheet("color: #757575; font-size: 12px;")

        info.addWidget(name_lbl)
        info.addWidget(owner_lbl)
        info.addWidget(loc_lbl)
        info.addWidget(phone_lbl)

        lay.addLayout(info, stretch=2)

        # Stock/Price block
        stock_block = QVBoxLayout()
        stock_block.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        qty_lbl = QLabel(f"Stock : {stock.stock_quantity:.0f} Bags")
        qty_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {GREEN_PRIMARY};"
        )
        price_lbl = QLabel(f"Price : {stock.selling_price:.0f} Tk/kg")
        price_lbl.setStyleSheet("font-size: 13px; color: #424242;")
        status_lbl = QLabel("● Available")
        status_lbl.setStyleSheet("color: #388E3C; font-size: 12px; font-weight: bold;")

        stock_block.addWidget(qty_lbl)
        stock_block.addWidget(price_lbl)
        stock_block.addWidget(status_lbl)

        lay.addLayout(stock_block, stretch=1)
        return card
