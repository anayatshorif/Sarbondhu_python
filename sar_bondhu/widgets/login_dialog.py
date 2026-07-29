"""Login dialog — used for both admin and dealer login."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, Signal
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, WHITE


class LoginDialog(QDialog):
    """Modal login dialog. Emits login_success(role, user_obj) on success."""

    login_success = Signal(str, object)

    def __init__(self, role: str, parent=None):
        """
        role: 'admin' or 'dealer'
        """
        super().__init__(parent)
        self.role = role
        self.setWindowTitle(f"SAR-BONDHU — {'Admin' if role == 'admin' else 'Dealer'} Login")
        self.setMinimumSize(380, 320)
        self.setMaximumWidth(500)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(14)

        # Header
        title = QLabel(f"{'Admin' if self.role == 'admin' else 'Dealer'} Login")
        title.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {GREEN_DARK};"
        )
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("SAR-BONDHU Fertilizer System")
        subtitle.setStyleSheet("font-size: 11px; color: #757575;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #E0E0E0;")

        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setMinimumHeight(38)

        # Password
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Password")
        self.password_input.setMinimumHeight(38)
        self.password_input.returnPressed.connect(self._attempt_login)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.setObjectName("PrimaryBtn")
        login_btn.setMinimumHeight(40)
        login_btn.clicked.connect(self._attempt_login)

        # Cancel
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("SecondaryBtn")
        cancel_btn.setMinimumHeight(36)
        cancel_btn.clicked.connect(self.reject)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(sep)
        layout.addWidget(QLabel("Username:"))
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.password_input)
        layout.addSpacing(4)
        layout.addWidget(login_btn)
        layout.addWidget(cancel_btn)

    def _attempt_login(self):
        from sar_bondhu.services.auth_service import login_admin, login_dealer
        from sar_bondhu.auth.session import Session

        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Input Error", "Please enter username and password.")
            return

        if self.role == "admin":
            ok, user = login_admin(username, password)
        else:
            ok, user = login_dealer(username, password)

        if ok:
            Session.login(self.role, user)
            self.login_success.emit(self.role, user)
            self.accept()
        else:
            QMessageBox.critical(self, "Login Failed",
                                  "Invalid username or password.\nPlease try again.")
            self.password_input.clear()
            self.password_input.setFocus()
