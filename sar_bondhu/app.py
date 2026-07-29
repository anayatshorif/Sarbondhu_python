"""
SAR-BONDHU application entry point.
"""
import sys
import os

# Ensure the project root is on the path regardless of how the script is invoked
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from PySide6.QtWidgets import QApplication, QSplashScreen, QLabel
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor, QPalette

from sar_bondhu.database.connection import init_db
from sar_bondhu.database.seed import seed_if_empty
from sar_bondhu.views.main_window import MainWindow


def create_splash(app: QApplication) -> QSplashScreen:
    """Create a simple splash screen."""
    from PySide6.QtGui import QPixmap, QPainter, QBrush
    from PySide6.QtCore import QRect

    pixmap = QPixmap(520, 300)
    pixmap.fill(QColor("#1B5E20"))

    painter = QPainter(pixmap)
    painter.setPen(QColor("white"))
    painter.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
    painter.drawText(QRect(0, 80, 520, 60), Qt.AlignmentFlag.AlignCenter, "🌿 SAR-BONDHU")
    painter.setFont(QFont("Segoe UI", 12))
    painter.setPen(QColor("#A5D6A7"))
    painter.drawText(QRect(0, 150, 520, 30), Qt.AlignmentFlag.AlignCenter,
                     "Fertilizer Database & Online Tracking System")
    painter.setPen(QColor("#81C784"))
    painter.setFont(QFont("Segoe UI", 10))
    painter.drawText(QRect(0, 195, 520, 25), Qt.AlignmentFlag.AlignCenter,
                     "Bangladesh Department of Agriculture")
    painter.drawText(QRect(0, 250, 520, 30), Qt.AlignmentFlag.AlignCenter,
                     "Loading…")
    painter.end()

    splash = QSplashScreen(pixmap)
    splash.setWindowFlags(
        Qt.WindowType.SplashScreen | Qt.WindowType.WindowStaysOnTopHint
    )
    return splash


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("SAR-BONDHU")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Bangladesh Department of Agriculture")

    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Show splash
    splash = create_splash(app)
    splash.show()
    app.processEvents()

    # Initialise database
    try:
        init_db()
        seed_if_empty()
    except Exception as e:
        print(f"[ERROR] Database initialisation failed: {e}")
        sys.exit(1)

    # Launch main window
    window = MainWindow()

    def _launch():
        splash.finish(window)
        window.show()

    QTimer.singleShot(1500, _launch)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
