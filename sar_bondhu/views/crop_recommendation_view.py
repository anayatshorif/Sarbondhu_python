"""Crop Recommendation view — public page for farmers."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt
from sar_bondhu.services.crop_service import CropService
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, LIGHT_GRAY


class CropRecommendationView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load_crops()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # Header
        title = QLabel("🌱 Crop Fertilizer Recommendation")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        subtitle = QLabel(
            "Select a crop to see which fertilizers are recommended."
        )
        subtitle.setObjectName("Muted")
        root.addWidget(subtitle)

        # Crop selector
        sel_row = QHBoxLayout()
        sel_row.setSpacing(10)
        crop_label = QLabel("Select Crop:")
        crop_label.setStyleSheet("font-weight: 600; font-size: 13px;")
        self._crop_cb = QComboBox()
        self._crop_cb.setMinimumHeight(38)
        self._crop_cb.setMinimumWidth(220)
        self._crop_cb.currentTextChanged.connect(self._on_crop_changed)
        sel_row.addWidget(crop_label)
        sel_row.addWidget(self._crop_cb)
        sel_row.addStretch()
        root.addLayout(sel_row)

        # Results scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._results_widget = QWidget()
        self._results_layout = QVBoxLayout(self._results_widget)
        self._results_layout.setSpacing(12)
        self._results_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self._results_widget)
        root.addWidget(scroll)

    def _load_crops(self):
        crops = CropService.get_all_crops()
        self._crop_cb.clear()
        self._crop_cb.addItem("-- Select a Crop --")
        for c in crops:
            self._crop_cb.addItem(c)

    def refresh(self):
        self._load_crops()

    def _on_crop_changed(self, crop: str):
        self._clear_results()
        if not crop or crop.startswith("--"):
            return

        recs = CropService.get_fertilizers_for_crop(crop)
        if not recs:
            lbl = QLabel(f"No recommendations found for {crop}.")
            lbl.setObjectName("Muted")
            self._results_layout.addWidget(lbl)
            return

        heading = QLabel(f"Recommended Fertilizers for {crop}:")
        heading.setObjectName("SectionTitle")
        self._results_layout.addWidget(heading)

        for rec in recs:
            fert = FertilizerService.get_by_id(rec.fertilizer_id)
            if not fert:
                continue
            card = self._make_fert_card(fert)
            self._results_layout.addWidget(card)

        self._results_layout.addStretch()

    def _clear_results(self):
        while self._results_layout.count():
            item = self._results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _make_fert_card(self, fert) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QHBoxLayout(card)
        lay.setContentsMargins(20, 14, 20, 14)
        lay.setSpacing(20)

        info = QVBoxLayout()
        name = QLabel(fert.name)
        name.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {GREEN_DARK};")
        cat = QLabel(fert.category)
        cat.setStyleSheet(
            f"background-color: {GREEN_PRIMARY}; color: white; "
            "border-radius: 4px; padding: 2px 8px; font-size: 11px;"
        )
        cat.setFixedWidth(100)
        npk = QLabel(f"NPK: {fert.npk_ratio or 'N/A'}")
        npk.setStyleSheet("color: #757575; font-size: 12px;")
        info.addWidget(name)
        info.addWidget(cat)
        info.addWidget(npk)

        price = QLabel(f"৳ {fert.unit_price:,.2f} / kg")
        price.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {GREEN_PRIMARY};"
        )

        lay.addLayout(info, stretch=2)
        lay.addWidget(price)
        return card
