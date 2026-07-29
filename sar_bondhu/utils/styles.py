"""
Central stylesheet constants.
Professional green government-dashboard theme.
"""

# Colour palette
GREEN_PRIMARY = "#2E7D32"
GREEN_DARK = "#1B5E20"
GREEN_LIGHT = "#4CAF50"
GREEN_ACCENT = "#81C784"
WHITE = "#FFFFFF"
LIGHT_GRAY = "#F5F5F5"
GRAY = "#E0E0E0"
DARK_TEXT = "#212121"
MEDIUM_TEXT = "#424242"
MUTED_TEXT = "#757575"
RED_ALERT = "#C62828"
ORANGE_WARN = "#E65100"

APP_STYLESHEET = f"""
/* ─── Global ─────────────────────────────────────────── */
QWidget {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 11px;
    color: {DARK_TEXT};
    background-color: {LIGHT_GRAY};
}}

/* ─── Main Window ─────────────────────────────────────── */
QMainWindow {{
    background-color: {LIGHT_GRAY};
}}

/* ─── Sidebar ─────────────────────────────────────────── */
#Sidebar {{
    background-color: {GREEN_DARK};
    color: {WHITE};
    min-width: 200px;
    max-width: 200px;
}}

#SidebarTitle {{
    color: {WHITE};
    font-size: 14px;
    font-weight: bold;
    padding: 14px 12px 6px 12px;
}}

#SidebarSubtitle {{
    color: {GREEN_ACCENT};
    font-size: 10px;
    padding: 0 12px 14px 12px;
}}

QPushButton#NavButton {{
    background-color: transparent;
    color: {WHITE};
    border: none;
    text-align: left;
    padding: 8px 14px;
    font-size: 11px;
    border-radius: 0;
    min-height: 32px;
}}

QPushButton#NavButton:hover {{
    background-color: {GREEN_PRIMARY};
}}

QPushButton#NavButton:checked {{
    background-color: {GREEN_PRIMARY};
    border-left: 4px solid {GREEN_ACCENT};
    font-weight: bold;
}}

/* ─── Cards ───────────────────────────────────────────── */
QFrame#Card {{
    background-color: {WHITE};
    border-radius: 8px;
    border: 1px solid {GRAY};
}}

QFrame#StatCard {{
    background-color: {WHITE};
    border-radius: 8px;
    border: 1px solid {GRAY};
    padding: 10px;
}}

/* ─── Buttons ─────────────────────────────────────────── */
QPushButton#PrimaryBtn {{
    background-color: {GREEN_PRIMARY};
    color: {WHITE};
    border: none;
    border-radius: 5px;
    padding: 6px 16px;
    font-weight: bold;
    font-size: 11px;
    min-height: 28px;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: {GREEN_LIGHT};
}}
QPushButton#PrimaryBtn:disabled {{
    background-color: {GRAY};
    color: {MUTED_TEXT};
}}

QPushButton#DangerBtn {{
    background-color: {RED_ALERT};
    color: {WHITE};
    border: none;
    border-radius: 5px;
    padding: 6px 12px;
    font-weight: bold;
    font-size: 10px;
    min-height: 26px;
}}
QPushButton#DangerBtn:hover {{
    background-color: #E53935;
}}

QPushButton#SecondaryBtn {{
    background-color: {WHITE};
    color: {GREEN_PRIMARY};
    border: 1px solid {GREEN_PRIMARY};
    border-radius: 5px;
    padding: 5px 12px;
    font-size: 10px;
    min-height: 26px;
}}
QPushButton#SecondaryBtn:hover {{
    background-color: {LIGHT_GRAY};
}}

QPushButton#ViewBtn {{
    background-color: {GREEN_PRIMARY};
    color: {WHITE};
    border: none;
    border-radius: 4px;
    padding: 4px 10px;
    font-size: 10px;
    min-height: 24px;
}}
QPushButton#ViewBtn:hover {{
    background-color: {GREEN_LIGHT};
}}

/* ─── Inputs ──────────────────────────────────────────── */
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background-color: {WHITE};
    border: 1px solid {GRAY};
    border-radius: 4px;
    padding: 5px 8px;
    font-size: 11px;
    min-height: 28px;
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
    border: 2px solid {GREEN_PRIMARY};
}}
QComboBox::drop-down {{
    border: none;
    padding-right: 6px;
}}

/* ─── Tables ──────────────────────────────────────────── */
QTableWidget {{
    background-color: {WHITE};
    border: 1px solid {GRAY};
    gridline-color: {GRAY};
    border-radius: 5px;
    alternate-background-color: #FAFAFA;
    font-size: 10px;
}}
QTableWidget::item {{
    padding: 4px 6px;
}}
QTableWidget::item:selected {{
    background-color: {GREEN_ACCENT};
    color: {DARK_TEXT};
}}
QHeaderView::section {{
    background-color: {GREEN_PRIMARY};
    color: {WHITE};
    padding: 6px 8px;
    border: none;
    font-weight: bold;
    font-size: 10px;
    min-height: 28px;
}}

/* ─── ScrollBar ───────────────────────────────────────── */
QScrollBar:vertical {{
    width: 8px;
    background: {LIGHT_GRAY};
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {GREEN_ACCENT};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

/* ─── Labels ──────────────────────────────────────────── */
QLabel#PageTitle {{
    font-size: 18px;
    font-weight: bold;
    color: {GREEN_DARK};
}}
QLabel#SectionTitle {{
    font-size: 13px;
    font-weight: bold;
    color: {GREEN_PRIMARY};
}}
QLabel#Muted {{
    color: {MUTED_TEXT};
    font-size: 10px;
}}

/* ─── GroupBox ────────────────────────────────────────── */
QGroupBox {{
    border: 1px solid {GRAY};
    border-radius: 6px;
    margin-top: 12px;
    padding: 10px;
    background-color: {WHITE};
    font-size: 11px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 8px;
    top: -6px;
    background-color: {WHITE};
    color: {GREEN_PRIMARY};
    font-weight: bold;
    padding: 0 4px;
}}

/* ─── Tabs ────────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {GRAY};
    border-radius: 5px;
    background: {WHITE};
}}
QTabBar::tab {{
    background: {LIGHT_GRAY};
    color: {MEDIUM_TEXT};
    padding: 6px 14px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 2px;
    font-size: 10px;
    min-height: 24px;
}}
QTabBar::tab:selected {{
    background: {WHITE};
    color: {GREEN_PRIMARY};
    font-weight: bold;
    border-bottom: 2px solid {GREEN_PRIMARY};
}}

/* ─── MessageBox ──────────────────────────────────────── */
QMessageBox {{
    background-color: {WHITE};
    font-size: 11px;
}}
"""

# Fertilizer card stylesheet (inline, for dynamic widgets)
CARD_STYLE = f"""
    QFrame {{
        background-color: {WHITE};
        border-radius: 10px;
        border: 1px solid {GRAY};
    }}
    QFrame:hover {{
        border: 1px solid {GREEN_ACCENT};
    }}
"""
