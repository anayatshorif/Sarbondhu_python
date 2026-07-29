"""Dealer Profile & Change Password View."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QLineEdit, QFormLayout, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt
from sar_bondhu.auth.session import Session
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK
from sar_bondhu.utils.helpers import format_date


class DealerProfileView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(20)

        title = QLabel("My Profile")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        # Profile card
        self._profile_card = QFrame()
        self._profile_card.setObjectName("Card")
        pc_layout = QVBoxLayout(self._profile_card)
        pc_layout.setContentsMargins(24, 20, 24, 20)
        pc_layout.setSpacing(10)

        self._profile_labels = {}
        fields = ["Name", "Username", "Phone", "Email",
                  "Shop Name", "District", "Upazila", "Address", "Joined"]
        for f in fields:
            row = QHBoxLayout()
            key_lbl = QLabel(f"{f}:")
            key_lbl.setStyleSheet("font-weight: 600; min-width: 100px; color: #757575;")
            val_lbl = QLabel("—")
            val_lbl.setStyleSheet("font-size: 13px;")
            self._profile_labels[f] = val_lbl
            row.addWidget(key_lbl)
            row.addWidget(val_lbl)
            row.addStretch()
            pc_layout.addLayout(row)

        root.addWidget(self._profile_card)

        # Change password
        pw_group = QGroupBox("Change Password")
        pw_layout = QFormLayout(pw_group)
        pw_layout.setSpacing(10)

        self._old_pw = QLineEdit()
        self._old_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self._old_pw.setPlaceholderText("Current password")
        self._new_pw = QLineEdit()
        self._new_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self._new_pw.setPlaceholderText("New password")
        self._confirm_pw = QLineEdit()
        self._confirm_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self._confirm_pw.setPlaceholderText("Confirm new password")

        pw_layout.addRow("Current Password:", self._old_pw)
        pw_layout.addRow("New Password:", self._new_pw)
        pw_layout.addRow("Confirm Password:", self._confirm_pw)

        change_btn = QPushButton("Change Password")
        change_btn.setObjectName("PrimaryBtn")
        change_btn.setFixedWidth(160)
        change_btn.clicked.connect(self._change_password)
        pw_layout.addRow("", change_btn)

        root.addWidget(pw_group)
        root.addStretch()

        self.refresh()

    def refresh(self):
        dealer = DealerService.get_by_id(Session.user_id())
        if not dealer:
            return
        self._profile_labels["Name"].setText(dealer.name)
        self._profile_labels["Username"].setText(dealer.username)
        self._profile_labels["Phone"].setText(dealer.phone or "—")
        self._profile_labels["Email"].setText(dealer.email or "—")
        self._profile_labels["Shop Name"].setText(dealer.shop_name or "—")
        self._profile_labels["District"].setText(dealer.district or "—")
        self._profile_labels["Upazila"].setText(dealer.upazila or "—")
        self._profile_labels["Address"].setText(dealer.address or "—")
        self._profile_labels["Joined"].setText(format_date(dealer.created_at))

    def _change_password(self):
        old = self._old_pw.text()
        new = self._new_pw.text()
        confirm = self._confirm_pw.text()

        if not old or not new:
            QMessageBox.warning(self, "Validation", "All fields are required.")
            return
        if new != confirm:
            QMessageBox.warning(self, "Validation", "New passwords do not match.")
            return
        if len(new) < 6:
            QMessageBox.warning(self, "Validation", "Password must be at least 6 characters.")
            return

        ok = DealerService.change_own_password(Session.user_id(), old, new)
        if ok:
            QMessageBox.information(self, "Success", "Password changed successfully.")
            self._old_pw.clear()
            self._new_pw.clear()
            self._confirm_pw.clear()
        else:
            QMessageBox.critical(self, "Failed", "Current password is incorrect.")
