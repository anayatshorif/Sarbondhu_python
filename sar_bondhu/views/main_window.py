"""
Main Application Window — top-level container.
Switches between: Home (public), Admin, and Dealer views.
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QStackedWidget, QPushButton, QSizePolicy,
    QFrame
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from sar_bondhu.utils.styles import APP_STYLESHEET, GREEN_PRIMARY, GREEN_DARK, WHITE
from sar_bondhu.auth.session import Session


class MainWindow(QMainWindow):
    """
    Root application window.
    Page stack:
        0 – Public view (Home + Fertilizer Detail + Crop Recs)
        1 – Admin Window
        2 – Dealer Window
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SAR-BONDHU — Fertilizer Database & Tracking System")
        self.setMinimumSize(1200, 750)
        self.resize(1400, 900)
        self.setStyleSheet(APP_STYLESHEET)
        # Center on screen
        from PySide6.QtGui import QScreen
        screen = self.screen().geometry()
        x = (screen.width() - 1400) // 2
        y = (screen.height() - 900) // 2
        self.move(x, y)

        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._build_public_view()

    # ── Public View ───────────────────────────────────────────────────────────

    def _build_public_view(self):
        """Build the public-facing view with top navbar and page switcher."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Top Navigation Bar ────────────────────────────────────
        navbar = QFrame()
        navbar.setObjectName("Sidebar")   # reuse sidebar style for navbar bg
        navbar.setFixedHeight(54)
        navbar.setStyleSheet(
            f"QFrame {{ background-color: {GREEN_DARK}; }}"
            f"QPushButton {{ background: transparent; color: white; border: none; "
            f"padding: 6px 16px; font-size: 13px; }}"
            f"QPushButton:hover {{ background-color: {GREEN_PRIMARY}; }}"
            f"QPushButton#active {{ background-color: {GREEN_PRIMARY}; "
            f"border-bottom: 3px solid #81C784; font-weight: bold; }}"
        )
        nb_layout = QHBoxLayout(navbar)
        nb_layout.setContentsMargins(16, 0, 16, 0)
        nb_layout.setSpacing(0)

        brand = QLabel("🌿 SAR-BONDHU")
        brand.setStyleSheet(
            f"color: white; font-size: 16px; font-weight: bold; padding-right: 24px;"
        )
        nb_layout.addWidget(brand)

        self._nav_home = QPushButton("Fertilizer Catalog")
        self._nav_home.setObjectName("active")
        self._nav_home.clicked.connect(lambda: self._show_public_page("home"))

        self._nav_crop = QPushButton("Crop Recommendations")
        self._nav_crop.clicked.connect(lambda: self._show_public_page("crops"))

        nb_layout.addWidget(self._nav_home)
        nb_layout.addWidget(self._nav_crop)
        nb_layout.addStretch()

        layout.addWidget(navbar)

        # ── Inner page stack ──────────────────────────────────────
        self._public_stack = QStackedWidget()

        from sar_bondhu.views.home_view import HomeView
        self._home_view = HomeView()
        self._home_view.open_details.connect(self._open_fertilizer_detail)
        self._public_stack.addWidget(self._home_view)   # index 0

        from sar_bondhu.views.crop_recommendation_view import CropRecommendationView
        self._crop_view = CropRecommendationView()
        self._public_stack.addWidget(self._crop_view)   # index 1

        # Detail view placeholder (added dynamically)
        self._detail_widget = None

        layout.addWidget(self._public_stack)

        self._stack.addWidget(container)   # stack index 0
        self._stack.setCurrentIndex(0)

    def _show_public_page(self, page: str):
        if page == "home":
            self._public_stack.setCurrentIndex(0)
            self._nav_home.setObjectName("active")
            self._nav_crop.setObjectName("")
        elif page == "crops":
            self._public_stack.setCurrentIndex(1)
            self._crop_view.refresh()
            self._nav_crop.setObjectName("active")
            self._nav_home.setObjectName("")
        # Re-apply styles
        self._nav_home.setStyleSheet("")
        self._nav_crop.setStyleSheet("")

    def _open_fertilizer_detail(self, fertilizer_id: int):
        """Replace any existing detail page and show it."""
        from sar_bondhu.views.fertilizer_detail_view import FertilizerDetailView
        if self._detail_widget:
            self._public_stack.removeWidget(self._detail_widget)
            self._detail_widget.deleteLater()

        self._detail_widget = FertilizerDetailView(fertilizer_id)
        self._detail_widget.back_requested.connect(
            lambda: self._show_public_page("home")
        )
        self._public_stack.addWidget(self._detail_widget)
        self._public_stack.setCurrentWidget(self._detail_widget)

    # ── Auth callbacks ────────────────────────────────────────────────────────

    def on_login_success(self, role: str, user):
        """Called after successful login — switch to the appropriate dashboard."""
        if role == "admin":
            self._show_admin()
        elif role == "dealer":
            self._show_dealer()

    def _show_admin(self):
        # Remove old admin window if exists
        self._teardown_role_window(1)
        from sar_bondhu.views.admin.admin_window import AdminWindow
        admin_win = AdminWindow()
        admin_win.logout_requested.connect(self._on_logout)
        self._stack.insertWidget(1, admin_win)
        self._stack.setCurrentIndex(1)

    def _show_dealer(self):
        self._teardown_role_window(1)
        from sar_bondhu.views.dealer.dealer_window import DealerWindow
        dealer_win = DealerWindow()
        dealer_win.logout_requested.connect(self._on_logout)
        self._stack.insertWidget(1, dealer_win)
        self._stack.setCurrentIndex(1)

    def _teardown_role_window(self, idx: int):
        """Remove old role window from stack if it exists."""
        if self._stack.count() > idx:
            w = self._stack.widget(idx)
            if w:
                self._stack.removeWidget(w)
                w.deleteLater()

    def _on_logout(self):
        """Return to the public home view."""
        self._teardown_role_window(1)
        self._stack.setCurrentIndex(0)
        self._home_view.refresh()
