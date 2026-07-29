"""Reusable dashboard stat card widget."""
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from sar_bondhu.utils.styles import GREEN_PRIMARY, GREEN_DARK, WHITE, LIGHT_GRAY


class StatCard(QFrame):
    """Shows a title, big number, and optional subtitle in a rounded card."""

    def __init__(self, title: str, value: str, subtitle: str = "",
                 accent_color: str = GREEN_PRIMARY, parent=None):
        super().__init__(parent)
        self.setObjectName("StatCard")
        self.setMinimumWidth(130)
        self.setMinimumHeight(90)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(3)

        self._title_lbl = QLabel(title)
        self._title_lbl.setStyleSheet(
            f"font-size: 9px; color: #757575; font-weight: 600; text-transform: uppercase;"
        )

        self._value_lbl = QLabel(value)
        self._value_lbl.setStyleSheet(
            f"font-size: 22px; font-weight: bold; color: {accent_color};"
        )

        self._sub_lbl = QLabel(subtitle)
        self._sub_lbl.setStyleSheet("font-size: 9px; color: #9E9E9E;")

        layout.addWidget(self._title_lbl)
        layout.addWidget(self._value_lbl)
        if subtitle:
            layout.addWidget(self._sub_lbl)

    def set_value(self, value: str) -> None:
        self._value_lbl.setText(value)

    def set_subtitle(self, text: str) -> None:
        self._sub_lbl.setText(text)
