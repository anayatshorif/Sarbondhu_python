from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)
from PySide6.QtCore import Qt, Signal
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, GRAY, WHITE, MUTED_TEXT


class FertilizerCard(QFrame):
    """Compact card displaying key fertilizer info with a View Details button."""

    view_details = Signal(int)   # emits fertilizer_id

    def __init__(self, fertilizer, parent=None):
        super().__init__(parent)
        self.fertilizer_id = fertilizer.id
        self.setObjectName("Card")
        self.setMinimumWidth(160)
        self.setMaximumWidth(280)
        self.setMinimumHeight(160)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        # Category badge
        category_lbl = QLabel(fertilizer.category)
        category_lbl.setStyleSheet(
            f"background-color: {GREEN_PRIMARY}; color: white; "
            f"border-radius: 3px; padding: 2px 6px; font-size: 9px; font-weight: bold;"
        )
        category_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        category_lbl.setFixedHeight(18)

        # Name
        name_lbl = QLabel(fertilizer.name)
        name_lbl.setStyleSheet(
            f"font-size: 12px; font-weight: bold; color: {GREEN_DARK};"
        )
        name_lbl.setWordWrap(True)

        # NPK row
        npk_lbl = QLabel(f"NPK: {fertilizer.npk_ratio or 'N/A'}")
        npk_lbl.setStyleSheet(f"color: {MUTED_TEXT}; font-size: 10px;")

        # Price row
        price_lbl = QLabel(f"৳ {fertilizer.unit_price:,.2f} / kg")
        price_lbl.setStyleSheet(
            f"color: {GREEN_PRIMARY}; font-size: 11px; font-weight: bold;"
        )

        # Button
        btn = QPushButton("View Details")
        btn.setObjectName("ViewBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(26)
        btn.setStyleSheet(
            f"QPushButton#ViewBtn {{ padding: 3px 8px; font-size: 9px; }}"
        )
        btn.clicked.connect(lambda: self.view_details.emit(self.fertilizer_id))

        layout.addWidget(category_lbl)
        layout.addWidget(name_lbl)
        layout.addWidget(npk_lbl)
        layout.addStretch()
        layout.addWidget(price_lbl)
        layout.addWidget(btn)
