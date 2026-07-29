"""Admin Dealer Management — CRUD for dealers."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QLineEdit, QDialogButtonBox,
    QMessageBox, QCheckBox
)
from PySide6.QtCore import Qt
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.utils.validators import is_empty, is_valid_phone, is_valid_email


# ─── Dealer Form Dialog ───────────────────────────────────────────────────────

class DealerFormDialog(QDialog):
    def __init__(self, dealer=None, parent=None):
        super().__init__(parent)
        self._dealer = dealer
        self.setWindowTitle("Edit Dealer" if dealer else "Add Dealer")
        self.setMinimumWidth(520)
        self.setModal(True)
        self._build_ui()
        if dealer:
            self._populate(dealer)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(20, 16, 20, 16)

        form = QFormLayout()
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self._name = QLineEdit()
        self._username = QLineEdit()
        self._password = QLineEdit()
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        self._password.setPlaceholderText("Leave blank to keep existing password")
        self._phone = QLineEdit()
        self._phone.setPlaceholderText("01XXXXXXXXX")
        self._email = QLineEdit()
        self._shop_name = QLineEdit()
        self._district = QLineEdit()
        self._upazila = QLineEdit()
        self._address = QLineEdit()
        self._active = QCheckBox("Active")
        self._active.setChecked(True)

        form.addRow("Full Name *", self._name)
        form.addRow("Username *", self._username)
        form.addRow("Password *", self._password)
        form.addRow("Phone", self._phone)
        form.addRow("Email", self._email)
        form.addRow("Shop Name", self._shop_name)
        form.addRow("District", self._district)
        form.addRow("Upazila", self._upazila)
        form.addRow("Address", self._address)
        form.addRow("", self._active)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # In edit mode, username is read-only
        if self._dealer:
            self._username.setReadOnly(True)
            self._username.setStyleSheet("background-color: #F5F5F5;")

    def _populate(self, d):
        self._name.setText(d.name)
        self._username.setText(d.username)
        self._phone.setText(d.phone or "")
        self._email.setText(d.email or "")
        self._shop_name.setText(d.shop_name or "")
        self._district.setText(d.district or "")
        self._upazila.setText(d.upazila or "")
        self._address.setText(d.address or "")
        self._active.setChecked(d.status)

    def _validate_and_accept(self):
        if is_empty(self._name.text()):
            QMessageBox.warning(self, "Validation", "Name is required.")
            return
        if not self._dealer and is_empty(self._username.text()):
            QMessageBox.warning(self, "Validation", "Username is required.")
            return
        if not self._dealer and is_empty(self._password.text()):
            QMessageBox.warning(self, "Validation", "Password is required for new dealer.")
            return
        phone = self._phone.text().strip()
        if phone and not is_valid_phone(phone):
            QMessageBox.warning(self, "Validation",
                                 "Enter a valid Bangladeshi phone (e.g. 01712345678).")
            return
        email = self._email.text().strip()
        if email and not is_valid_email(email):
            QMessageBox.warning(self, "Validation", "Enter a valid email address.")
            return
        self.accept()

    def get_data(self) -> dict:
        return {
            "name": self._name.text().strip(),
            "username": self._username.text().strip(),
            "password": self._password.text(),
            "phone": self._phone.text().strip(),
            "email": self._email.text().strip(),
            "shop_name": self._shop_name.text().strip(),
            "district": self._district.text().strip(),
            "upazila": self._upazila.text().strip(),
            "address": self._address.text().strip(),
            "status": self._active.isChecked(),
        }


# ─── Reset Password Dialog ────────────────────────────────────────────────────

class ResetPasswordDialog(QDialog):
    def __init__(self, dealer_name: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Reset Password — {dealer_name}")
        self.setFixedWidth(360)
        self.setModal(True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        layout.addWidget(QLabel(f"Set new password for <b>{dealer_name}</b>:"))
        self._pw = QLineEdit()
        self._pw.setEchoMode(QLineEdit.EchoMode.Password)
        self._pw.setPlaceholderText("New password")
        self._pw2 = QLineEdit()
        self._pw2.setEchoMode(QLineEdit.EchoMode.Password)
        self._pw2.setPlaceholderText("Confirm password")
        layout.addWidget(self._pw)
        layout.addWidget(self._pw2)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self._check)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _check(self):
        if not self._pw.text():
            QMessageBox.warning(self, "Validation", "Password cannot be empty.")
            return
        if self._pw.text() != self._pw2.text():
            QMessageBox.warning(self, "Validation", "Passwords do not match.")
            return
        self.accept()

    def new_password(self) -> str:
        return self._pw.text()


# ─── Main View ────────────────────────────────────────────────────────────────

class DealerManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("Dealer Management")
        title.setObjectName("PageTitle")
        add_btn = QPushButton("+ Add Dealer")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self._add_dealer)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_btn)
        root.addLayout(header)

        # Search
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search dealers…")
        self._search.setMinimumHeight(36)
        self._search.textChanged.connect(self.refresh)
        root.addWidget(self._search)

        # Table
        self._table = QTableWidget(0, 8)
        self._table.setHorizontalHeaderLabels(
            ["ID", "Name", "Username", "Shop", "District", "Phone", "Status", "Actions"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

    def refresh(self):
        keyword = self._search.text().strip() if hasattr(self, "_search") else ""
        dealers = DealerService.get_all()
        if keyword:
            kw = keyword.lower()
            dealers = [d for d in dealers
                       if kw in (d.name or "").lower()
                       or kw in (d.shop_name or "").lower()
                       or kw in (d.district or "").lower()]

        self._table.setRowCount(0)
        for d in dealers:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(str(d.id)))
            self._table.setItem(row, 1, QTableWidgetItem(d.name))
            self._table.setItem(row, 2, QTableWidgetItem(d.username))
            self._table.setItem(row, 3, QTableWidgetItem(d.shop_name or ""))
            self._table.setItem(row, 4, QTableWidgetItem(d.district or ""))
            self._table.setItem(row, 5, QTableWidgetItem(d.phone or ""))

            status_item = QTableWidgetItem("Active" if d.status else "Inactive")
            status_item.setForeground(
                Qt.GlobalColor.darkGreen if d.status else Qt.GlobalColor.red
            )
            self._table.setItem(row, 6, status_item)

            # Actions
            aw = QWidget()
            al = QHBoxLayout(aw)
            al.setContentsMargins(4, 2, 4, 2)
            al.setSpacing(4)

            edit_btn = QPushButton("Edit")
            edit_btn.setObjectName("SecondaryBtn")
            edit_btn.setFixedWidth(50)
            edit_btn.clicked.connect(lambda _, did=d.id: self._edit_dealer(did))

            toggle_lbl = "Deactivate" if d.status else "Activate"
            toggle_btn = QPushButton(toggle_lbl)
            toggle_btn.setObjectName("SecondaryBtn")
            toggle_btn.setFixedWidth(80)
            toggle_btn.clicked.connect(
                lambda _, did=d.id, st=d.status: self._toggle_status(did, st)
            )

            reset_btn = QPushButton("Pwd")
            reset_btn.setObjectName("SecondaryBtn")
            reset_btn.setFixedWidth(45)
            reset_btn.clicked.connect(lambda _, did=d.id, dn=d.name: self._reset_password(did, dn))

            del_btn = QPushButton("Del")
            del_btn.setObjectName("DangerBtn")
            del_btn.setFixedWidth(42)
            del_btn.clicked.connect(lambda _, did=d.id: self._delete_dealer(did))

            for btn in [edit_btn, toggle_btn, reset_btn, del_btn]:
                al.addWidget(btn)

            self._table.setCellWidget(row, 7, aw)

        self._table.resizeRowsToContents()

    def _add_dealer(self):
        dlg = DealerFormDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                DealerService.create(
                    name=data["name"], username=data["username"],
                    password=data["password"], phone=data["phone"],
                    email=data["email"], shop_name=data["shop_name"],
                    district=data["district"], upazila=data["upazila"],
                    address=data["address"],
                )
                QMessageBox.information(self, "Success", "Dealer created successfully.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create dealer:\n{e}")

    def _edit_dealer(self, did: int):
        d = DealerService.get_by_id(did)
        if not d:
            return
        dlg = DealerFormDialog(d, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                DealerService.update(
                    did, name=data["name"], phone=data["phone"],
                    email=data["email"], shop_name=data["shop_name"],
                    district=data["district"], upazila=data["upazila"],
                    address=data["address"],
                )
                DealerService.set_status(did, data["status"])
                QMessageBox.information(self, "Updated", "Dealer updated.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Update failed:\n{e}")

    def _toggle_status(self, did: int, current_status: bool):
        new = not current_status
        DealerService.set_status(did, new)
        self.refresh()

    def _reset_password(self, did: int, name: str):
        dlg = ResetPasswordDialog(name, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            DealerService.reset_password(did, dlg.new_password())
            QMessageBox.information(self, "Done", "Password reset successfully.")

    def _delete_dealer(self, did: int):
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Delete this dealer? All sales and stock for this dealer will also be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            DealerService.delete(did)
            self.refresh()
