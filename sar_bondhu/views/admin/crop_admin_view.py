"""Admin Crop Recommendation Management."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QLineEdit, QComboBox,
    QDialogButtonBox, QMessageBox
)
from PySide6.QtCore import Qt
from sar_bondhu.services.crop_service import CropService
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.crop_repository import CropRepository


class AddCropDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Crop Recommendation")
        self.setFixedWidth(380)
        self.setModal(True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        form = QFormLayout()
        self._crop = QLineEdit()
        self._crop.setPlaceholderText("e.g. Rice")
        self._fert_cb = QComboBox()
        self._fertilizers = FertilizerService.get_all_active()
        for f in self._fertilizers:
            self._fert_cb.addItem(f.name, f.id)
        form.addRow("Crop Name *", self._crop)
        form.addRow("Fertilizer *", self._fert_cb)
        layout.addLayout(form)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _validate(self):
        if not self._crop.text().strip():
            QMessageBox.warning(self, "Validation", "Crop name is required.")
            return
        self.accept()

    def get_data(self):
        return {
            "crop_name": self._crop.text().strip().title(),
            "fertilizer_id": self._fert_cb.currentData(),
        }


class CropAdminView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Crop Recommendations")
        title.setObjectName("PageTitle")
        add_btn = QPushButton("+ Add Recommendation")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self._add_rec)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_btn)
        root.addLayout(header)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(
            ["ID", "Crop", "Fertilizer", "Action"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

    def refresh(self):
        session = get_session()
        try:
            recs = CropRepository(session).get_all()
        finally:
            session.close()

        self._table.setRowCount(0)
        for r in recs:
            row = self._table.rowCount()
            self._table.insertRow(row)
            fert_name = r.fertilizer.name if r.fertilizer else "N/A"
            self._table.setItem(row, 0, QTableWidgetItem(str(r.id)))
            self._table.setItem(row, 1, QTableWidgetItem(r.crop_name))
            self._table.setItem(row, 2, QTableWidgetItem(fert_name))

            aw = QWidget()
            al = QHBoxLayout(aw)
            al.setContentsMargins(4, 2, 4, 2)
            del_btn = QPushButton("Delete")
            del_btn.setObjectName("DangerBtn")
            del_btn.setFixedWidth(65)
            del_btn.clicked.connect(lambda _, rid=r.id: self._delete(rid))
            al.addWidget(del_btn)
            self._table.setCellWidget(row, 3, aw)

    def _add_rec(self):
        dlg = AddCropDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            CropService.add_recommendation(data["crop_name"], data["fertilizer_id"])
            self.refresh()

    def _delete(self, rid: int):
        reply = QMessageBox.question(
            self, "Confirm", "Delete this recommendation?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            CropService.delete_recommendation(rid)
            self.refresh()
