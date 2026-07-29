"""
Dealer Window — sidebar with dealer-specific navigation.
"""
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
    QLabel, QStackedWidget, QFrame, QMessageBox
)
from PySide6.QtCore import Signal
from sar_bondhu.auth.session import Session
from sar_bondhu.utils.styles import GREEN_DARK, GREEN_ACCENT


class DealerWindow(QWidget):
    """Dealer panel with sidebar navigation."""

    logout_requested = Signal()

    NAV_ITEMS = [
        ("🏠  Dashboard", "dashboard"),
        ("🛒  New Sale", "new_sale"),
        ("📋  Sales History", "history"),
        ("👤  My Profile", "profile"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nav_buttons = {}
        self._pages = {}
        self._build_ui()
        self._navigate("dashboard")

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ──────────────────────────────────────────────
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(0, 0, 0, 0)
        sb_layout.setSpacing(0)

        brand_title = QLabel("SAR-BONDHU")
        brand_title.setObjectName("SidebarTitle")
        brand_subtitle = QLabel("Dealer Portal")
        brand_subtitle.setObjectName("SidebarSubtitle")
        sb_layout.addWidget(brand_title)
        sb_layout.addWidget(brand_subtitle)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: rgba(255,255,255,0.15);")
        sep.setFixedHeight(1)
        sb_layout.addWidget(sep)
        sb_layout.addSpacing(8)

        for label, key in self.NAV_ITEMS:
            btn = QPushButton(label)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.clicked.connect(lambda _, k=key: self._navigate(k))
            btn.setMinimumHeight(40)
            self._nav_buttons[key] = btn
            sb_layout.addWidget(btn)

        sb_layout.addStretch()

        user_lbl = QLabel(f"👤 {Session.user_name() or 'Dealer'}")
        user_lbl.setStyleSheet(
            f"color: {GREEN_ACCENT}; font-size: 12px; padding: 8px 16px;"
        )
        sb_layout.addWidget(user_lbl)

        logout_btn = QPushButton("⏻  Logout")
        logout_btn.setObjectName("NavButton")
        logout_btn.setStyleSheet(
            "QPushButton#NavButton { color: #EF9A9A; }"
            "QPushButton#NavButton:hover { background-color: #B71C1C; }"
        )
        logout_btn.clicked.connect(self._on_logout)
        sb_layout.addWidget(logout_btn)
        sb_layout.addSpacing(8)

        root.addWidget(sidebar)

        # ── Content area ──────────────────────────────────────────
        self._stack = QStackedWidget()
        root.addWidget(self._stack, stretch=1)

    def _get_page(self, key: str) -> QWidget:
        if key not in self._pages:
            if key == "dashboard":
                from sar_bondhu.views.dealer.dealer_dashboard import DealerDashboard
                self._pages[key] = DealerDashboard()
            elif key == "new_sale":
                from sar_bondhu.views.dealer.sales_view import SalesView
                page = SalesView()
                page.sale_completed.connect(self._on_sale_completed)
                self._pages[key] = page
            elif key == "history":
                from sar_bondhu.views.dealer.sales_history_view import SalesHistoryView
                self._pages[key] = SalesHistoryView()
            elif key == "profile":
                from sar_bondhu.views.dealer.profile_view import DealerProfileView
                self._pages[key] = DealerProfileView()
            self._stack.addWidget(self._pages[key])
        return self._pages[key]

    def _navigate(self, key: str):
        page = self._get_page(key)
        self._stack.setCurrentWidget(page)
        if key in self._nav_buttons:
            self._nav_buttons[key].setChecked(True)
        if hasattr(page, "refresh"):
            page.refresh()

    def _on_sale_completed(self):
        """Refresh dashboard and stock after a sale."""
        if "dashboard" in self._pages:
            self._pages["dashboard"].refresh()

    def _on_logout(self):
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            Session.logout()
            self.logout_requested.emit()
