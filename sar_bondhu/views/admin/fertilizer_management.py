"""Admin Fertilizer Management — CRUD for fertilizers."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QLineEdit, QTextEdit, QDoubleSpinBox,
    QComboBox, QMessageBox, QCheckBox, QDialogButtonBox
)
from PySide6.QtCore import Qt
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.services.crop_service import CropService
from sar_bondhu.utils.validators import is_empty, is_non_negative


# ─── Fertilizer Form Dialog ───────────────────────────────────────────────────

class FertilizerFormDialog(QDialog):
    def __init__(self, fertilizer=None, parent=None):
        super().__init__(parent)
        self._fert = fertilizer
        self.setWindowTitle("Edit Fertilizer" if fertilizer else "Add Fertilizer")
        self.setMinimumWidth(500)
        self.setModal(True)
        self._build_ui()
        if fertilizer:
            self._populate(fertilizer)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        form = QFormLayout()
        form.setSpacing(10)

        self._name = QLineEdit()
        self._name.setPlaceholderText("e.g. Urea")

        self._category = QComboBox()
        for cat in ["Nitrogenous", "Phosphatic", "Potassic", "Mixed / Compound",
                    "Organic", "Micronutrient", "Other"]:
            self._category.addItem(cat)
        self._category.setEditable(True)

        self._npk = QLineEdit()
        self._npk.setPlaceholderText("e.g. 46-0-0")

        self._price = QDoubleSpinBox()
        self._price.setRange(0, 99999)
        self._price.setDecimals(2)
        self._price.setPrefix("৳ ")

        self._desc = QTextEdit()
        self._desc.setMaximumHeight(80)
        self._desc.setPlaceholderText("Short description…")

        self._usage = QTextEdit()
        self._usage.setMaximumHeight(80)
        self._usage.setPlaceholderText("Application instructions…")

        self._crops = QLineEdit()
        self._crops.setPlaceholderText("Rice, Wheat, Jute  (comma separated)")

        self._active = QCheckBox("Active")
        self._active.setChecked(True)

        form.addRow("Name *", self._name)
        form.addRow("Category *", self._category)
        form.addRow("NPK Ratio", self._npk)
        form.addRow("Unit Price *", self._price)
        form.addRow("Description", self._desc)
        form.addRow("Usage", self._usage)
        form.addRow("Suitable Crops", self._crops)
        form.addRow("", self._active)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _populate(self, f):
        self._name.setText(f.name)
        idx = self._category.findText(f.category)
        if idx >= 0:
            self._category.setCurrentIndex(idx)
        else:
            self._category.setEditText(f.category)
        self._npk.setText(f.npk_ratio or "")
        self._price.setValue(f.unit_price)
        self._desc.setPlainText(f.description or "")
        self._usage.setPlainText(f.usage or "")
        self._crops.setText(f.recommended_crops or "")
        self._active.setChecked(f.status)

    def _validate_and_accept(self):
        if is_empty(self._name.text()):
            QMessageBox.warning(self, "Validation", "Fertilizer name is required.")
            return
        if self._price.value() < 0:
            QMessageBox.warning(self, "Validation", "Price cannot be negative.")
            return
        self.accept()

    def get_data(self) -> dict:
        return {
            "name": self._name.text().strip(),
            "category": self._category.currentText().strip(),
            "npk_ratio": self._npk.text().strip(),
            "unit_price": self._price.value(),
            "description": self._desc.toPlainText().strip(),
            "usage": self._usage.toPlainText().strip(),
            "recommended_crops": self._crops.text().strip(),
            "status": self._active.isChecked(),
        }


# ─── Main View ────────────────────────────────────────────────────────────────

class FertilizerManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("Fertilizer Management")
        title.setObjectName("PageTitle")
        add_btn = QPushButton("+ Add Fertilizer")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.setFixedWidth(130)
        add_btn.clicked.connect(self._add_fertilizer)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_btn)
        root.addLayout(header)

        # Search
        search_row = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search fertilizers…")
        self._search.setMinimumHeight(32)
        self._search.setMaximumWidth(400)
        self._search.textChanged.connect(self.refresh)
        search_row.addWidget(self._search)
        search_row.addStretch()
        root.addLayout(search_row)

        # Table
        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["ID", "Name", "Category", "NPK", "Price ৳", "Status", "Actions"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        self._table.setMinimumHeight(300)
        root.addWidget(self._table)

    def refresh(self):
        keyword = self._search.text() if hasattr(self, "_search") else ""
        fertilizers = FertilizerService.search(keyword) if keyword else FertilizerService.get_all()
        self._table.setRowCount(0)

        for f in fertilizers:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(str(f.id)))
            self._table.setItem(row, 1, QTableWidgetItem(f.name))
            self._table.setItem(row, 2, QTableWidgetItem(f.category))
            self._table.setItem(row, 3, QTableWidgetItem(f.npk_ratio or ""))
            self._table.setItem(row, 4, QTableWidgetItem(f"৳ {f.unit_price:,.2f}"))
            status_item = QTableWidgetItem("Active" if f.status else "Inactive")
            status_item.setForeground(
                Qt.GlobalColor.darkGreen if f.status else Qt.GlobalColor.red
            )
            self._table.setItem(row, 5, status_item)

            # Action buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(6)

            edit_btn = QPushButton("Edit")
            edit_btn.setObjectName("SecondaryBtn")
            edit_btn.setFixedWidth(55)
            edit_btn.clicked.connect(lambda _, fid=f.id: self._edit_fertilizer(fid))

            del_btn = QPushButton("Delete")
            del_btn.setObjectName("DangerBtn")
            del_btn.setFixedWidth(60)
            del_btn.clicked.connect(lambda _, fid=f.id: self._delete_fertilizer(fid))

            action_layout.addWidget(edit_btn)
            action_layout.addWidget(del_btn)
            self._table.setCellWidget(row, 6, action_widget)

        self._table.resizeRowsToContents()

    def _add_fertilizer(self):
        dlg = FertilizerFormDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                FertilizerService.create(**data)
                QMessageBox.information(self, "Success", "Fertilizer added successfully.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add fertilizer:\n{e}")

    def _edit_fertilizer(self, fid: int):
        fert = FertilizerService.get_by_id(fid)
        if not fert:
            QMessageBox.warning(self, "Not Found", "Fertilizer not found.")
            return
        dlg = FertilizerFormDialog(fert, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                FertilizerService.update(fid, **data)
                QMessageBox.information(self, "Success", "Fertilizer updated.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update:\n{e}")

    def _delete_fertilizer(self, fid: int):
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this fertilizer?\n"
            "All associated stock and crop recommendations will be removed.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                FertilizerService.delete(fid)
                QMessageBox.information(self, "Deleted", "Fertilizer deleted.")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete:\n{e}")
