"""
Home View — publicly accessible fertilizer grid.
No login required. Farmers can browse, search, and filter.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QScrollArea, QGridLayout, QFrame,
    QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QTimer, Signal
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.widgets.fertilizer_card import FertilizerCard
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, LIGHT_GRAY


class HomeView(QWidget):
    """Main fertilizer browsing page — visible to all users."""

    open_details = Signal(int)   # emits fertilizer_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_results = []
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._do_search)
        self._resize_timer = QTimer()
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self._re_render)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(12)

        # ── Header ──────────────────────────────────────────────
        header = QHBoxLayout()
        header.setSpacing(8)
        title = QLabel("🌾 Fertilizer Catalog")
        title.setObjectName("PageTitle")
        header.addWidget(title)
        header.addStretch()

        # Login buttons
        self._dealer_btn = QPushButton("Dealer Login")
        self._dealer_btn.setObjectName("SecondaryBtn")
        self._dealer_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._dealer_btn.clicked.connect(self._on_dealer_login)
        self._dealer_btn.setFixedWidth(120)

        self._admin_btn = QPushButton("Admin Login")
        self._admin_btn.setObjectName("PrimaryBtn")
        self._admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._admin_btn.clicked.connect(self._on_admin_login)
        self._admin_btn.setFixedWidth(110)

        header.addWidget(self._dealer_btn)
        header.addWidget(self._admin_btn)
        root.addLayout(header)

        # ── Search / Filter bar ──────────────────────────────────
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self._search_box = QLineEdit()
        self._search_box.setPlaceholderText("🔍  Search fertilizer…")
        self._search_box.setMinimumHeight(36)
        self._search_box.setMaximumWidth(500)
        self._search_box.textChanged.connect(self._on_text_changed)

        self._category_cb = QComboBox()
        self._category_cb.setMinimumHeight(36)
        self._category_cb.setMaximumWidth(180)
        self._category_cb.currentTextChanged.connect(self._do_search)

        bar.addWidget(self._search_box)
        bar.addWidget(QLabel("Category:"))
        bar.addWidget(self._category_cb)
        bar.addStretch()
        root.addLayout(bar)

        # ── Result count ──────────────────────────────────────────
        self._count_lbl = QLabel("")
        self._count_lbl.setObjectName("Muted")
        root.addWidget(self._count_lbl)

        # ── Scroll area for card grid ──────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._grid_container = QWidget()
        self._grid_layout = QGridLayout(self._grid_container)
        self._grid_layout.setSpacing(12)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        scroll.setWidget(self._grid_container)
        root.addWidget(scroll)

    def _on_text_changed(self):
        self._search_timer.start(300)

    def _on_dealer_login(self):
        from sar_bondhu.widgets.login_dialog import LoginDialog
        dlg = LoginDialog("dealer", self)
        dlg.login_success.connect(self._on_login_success)
        dlg.exec()

    def _on_admin_login(self):
        from sar_bondhu.widgets.login_dialog import LoginDialog
        dlg = LoginDialog("admin", self)
        dlg.login_success.connect(self._on_login_success)
        dlg.exec()

    def _on_login_success(self, role, user):
        """Notify MainWindow to switch to the appropriate dashboard."""
        # Find main window and trigger navigation
        main = self.window()
        if hasattr(main, "on_login_success"):
            main.on_login_success(role, user)

    def _re_render(self):
        """Re-render the grid when window is resized."""
        if self._current_results:
            self._render_cards(self._current_results)

    def resizeEvent(self, event):
        """Handle window resize to re-layout cards."""
        super().resizeEvent(event)
        if self._current_results:
            self._resize_timer.start(150)

    def refresh(self):
        """Reload categories and fertilizers."""
        self._load_categories()
        self._do_search()

    def _load_categories(self):
        self._category_cb.blockSignals(True)
        current = self._category_cb.currentText()
        self._category_cb.clear()
        self._category_cb.addItem("All Categories")
        for cat in FertilizerService.get_categories():
            self._category_cb.addItem(cat)
        idx = self._category_cb.findText(current)
        if idx >= 0:
            self._category_cb.setCurrentIndex(idx)
        self._category_cb.blockSignals(False)

    def _do_search(self):
        keyword = self._search_box.text().strip()
        category = self._category_cb.currentText()
        if category == "All Categories":
            category = None

        self._current_results = FertilizerService.search(keyword, category)
        self._render_cards(self._current_results)
        self._count_lbl.setText(
            f"Showing {len(self._current_results)} fertilizer{'s' if len(self._current_results) != 1 else ''}"
        )

    def _clear_grid(self):
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def _render_cards(self, fertilizers):
        self._clear_grid()
        if not fertilizers:
            no_data = QLabel("No fertilizers found.")
            no_data.setObjectName("Muted")
            no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._grid_layout.addWidget(no_data, 0, 0)
            return

        # Responsive: 4 cols on wide, 3 cols on medium, 2 cols on narrow
        available_width = self._grid_container.width()
        if available_width > 1400:
            cols = 4
            card_width = 240
        elif available_width > 900:
            cols = 3
            card_width = 200
        else:
            cols = 2
            card_width = 180

        for i, f in enumerate(fertilizers):
            card = FertilizerCard(f)
            card.setFixedWidth(card_width)
            card.view_details.connect(self.open_details.emit)
            self._grid_layout.addWidget(card, i // cols, i % cols)
        
        # Add stretch at end to keep cards compact
        self._grid_layout.addItem(
            QSpacerItem(0, 0, QSizePolicy.Expanding, QSizePolicy.Expanding),
            (len(fertilizers) // cols) + 1, 0
        )
