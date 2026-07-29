"""
Admin Dashboard Window — sidebar navigation with all admin modules.
"""
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
    QLabel, QStackedWidget, QFrame, QSizePolicy,
    QSpacerItem, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from sar_bondhu.auth.session import Session
from sar_bondhu.utils.styles import GREEN_DARK, WHITE, GREEN_ACCENT


class AdminWindow(QWidget):
    """Full admin panel with sidebar navigation."""

    logout_requested = Signal()

    NAV_ITEMS = [
        ("🏠  Dashboard", "dashboard"),
        ("🌿  Fertilizers", "fertilizers"),
        ("👤  Dealers", "dealers"),
        ("📦  Stock", "stock"),
        ("📊  Reports", "reports"),
        ("🌱  Crop Recs", "crops"),
        ("📋  Activity Log", "activity"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nav_buttons = {}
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

        # Brand
        brand_title = QLabel("SAR-BONDHU")
        brand_title.setObjectName("SidebarTitle")
        brand_subtitle = QLabel("Admin Panel")
        brand_subtitle.setObjectName("SidebarSubtitle")
        sb_layout.addWidget(brand_title)
        sb_layout.addWidget(brand_subtitle)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: rgba(255,255,255,0.15);")
        sep.setFixedHeight(1)
        sb_layout.addWidget(sep)
        sb_layout.addSpacing(8)

        # Nav buttons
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

        # User info
        user_lbl = QLabel(f"👤 {Session.user_name() or 'Admin'}")
        user_lbl.setStyleSheet(
            f"color: {GREEN_ACCENT}; font-size: 12px; padding: 8px 16px;"
        )
        sb_layout.addWidget(user_lbl)

        # Logout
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

        # Lazy-load pages
        self._pages = {}

    def _get_page(self, key: str) -> QWidget:
        """Lazy-instantiate and cache pages."""
        if key not in self._pages:
            if key == "dashboard":
                from sar_bondhu.views.admin.dashboard import AdminDashboard
                self._pages[key] = AdminDashboard()
            elif key == "fertilizers":
                from sar_bondhu.views.admin.fertilizer_management import FertilizerManagementView
                self._pages[key] = FertilizerManagementView()
            elif key == "dealers":
                from sar_bondhu.views.admin.dealer_management import DealerManagementView
                self._pages[key] = DealerManagementView()
            elif key == "stock":
                from sar_bondhu.views.admin.stock_management import StockManagementView
                self._pages[key] = StockManagementView()
            elif key == "reports":
                from sar_bondhu.views.admin.reports_view import ReportsView
                self._pages[key] = ReportsView()
            elif key == "crops":
                from sar_bondhu.views.admin.crop_admin_view import CropAdminView
                self._pages[key] = CropAdminView()
            elif key == "activity":
                from sar_bondhu.views.admin.activity_view import ActivityLogView
                self._pages[key] = ActivityLogView()
            self._stack.addWidget(self._pages[key])
        return self._pages[key]

    def _navigate(self, key: str):
        page = self._get_page(key)
        self._stack.setCurrentWidget(page)
        if key in self._nav_buttons:
            self._nav_buttons[key].setChecked(True)
        # Refresh page data on navigation
        if hasattr(page, "refresh"):
            page.refresh()

    def _on_logout(self):
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            Session.logout()
            self.logout_requested.emit()
