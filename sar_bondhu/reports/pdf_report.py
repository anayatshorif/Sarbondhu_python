"""
PDF report generator using ReportLab.
Generates: Sales, Dealer, Stock, Inventory, Low-Stock reports.
"""
import os
from datetime import datetime
from typing import List

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph,
        Spacer, HRFlowable,
    )
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


_GREEN = colors.HexColor("#2E7D32") if REPORTLAB_AVAILABLE else None
_LIGHT_GREEN = colors.HexColor("#C8E6C9") if REPORTLAB_AVAILABLE else None
_WHITE = colors.white if REPORTLAB_AVAILABLE else None
_BLACK = colors.black if REPORTLAB_AVAILABLE else None


def _base_doc(path: str, title: str):
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title=title,
    )
    return doc


def _header(title: str, subtitle: str = "") -> list:
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Heading1"],
                         textColor=_GREEN, fontSize=16, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=styles["Normal"],
                         textColor=colors.grey, fontSize=10, spaceAfter=2)
    elems = [
        Paragraph("SAR-BONDHU – Fertilizer Tracking System", h1),
        Paragraph(title, ParagraphStyle("t", parent=styles["Heading2"],
                                         fontSize=13, spaceAfter=2)),
        Paragraph(subtitle or f"Generated: {datetime.now().strftime('%d %b %Y %I:%M %p')}", h2),
        HRFlowable(width="100%", thickness=1, color=_GREEN, spaceAfter=12),
    ]
    return elems


def _table(data: List[list], col_widths=None) -> Table:
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), _GREEN),
        ("TEXTCOLOR", (0, 0), (-1, 0), _WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [_WHITE, _LIGHT_GREEN]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BDBDBD")),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ])
    t.setStyle(style)
    return t


# ------------------------------------------------------------------
# Public generators
# ------------------------------------------------------------------

def generate_sales_report(sales, path: str, title: str = "Sales Report") -> str:
    """Generate a sales report PDF and return the file path."""
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab is not installed.")
    doc = _base_doc(path, title)
    elems = _header(title)

    headers = ["Invoice", "Date", "Dealer", "Fertilizer",
               "Qty", "Unit ৳", "Total ৳", "Customer"]
    rows = [headers]
    total_revenue = 0.0
    for s in sales:
        dealer_name = s.dealer.name if s.dealer else "N/A"
        fert_name = s.fertilizer.name if s.fertilizer else "N/A"
        rows.append([
            s.invoice_no,
            s.sale_date.strftime("%d/%m/%Y") if s.sale_date else "",
            dealer_name,
            fert_name,
            f"{s.quantity:.1f}",
            f"{s.unit_price:.2f}",
            f"{s.total_price:.2f}",
            s.customer_name or "",
        ])
        total_revenue += s.total_price

    elems.append(_table(rows, col_widths=[2.8*cm, 2.2*cm, 3*cm, 3*cm, 1.4*cm, 2*cm, 2.2*cm, 2.4*cm]))
    elems.append(Spacer(1, 0.4*cm))

    styles = getSampleStyleSheet()
    total_style = ParagraphStyle("total", parent=styles["Normal"],
                                  textColor=_GREEN, fontSize=11,
                                  fontName="Helvetica-Bold")
    elems.append(Paragraph(f"Total Revenue: ৳ {total_revenue:,.2f}  |  Records: {len(sales)}", total_style))

    doc.build(elems)
    return path


def generate_stock_report(stocks, path: str) -> str:
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab is not installed.")
    doc = _base_doc(path, "Stock Report")
    elems = _header("Stock Report")

    headers = ["Dealer", "Shop", "District", "Fertilizer", "Qty (Bags)", "Selling ৳"]
    rows = [headers]
    for s in stocks:
        dealer_name = s.dealer.name if s.dealer else "N/A"
        shop = s.dealer.shop_name if s.dealer else ""
        district = s.dealer.district if s.dealer else ""
        fert = s.fertilizer.name if s.fertilizer else "N/A"
        rows.append([dealer_name, shop, district, fert,
                     f"{s.stock_quantity:.1f}", f"{s.selling_price:.2f}"])

    elems.append(_table(rows))
    doc.build(elems)
    return path


def generate_dealer_report(dealers, path: str) -> str:
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab is not installed.")
    doc = _base_doc(path, "Dealer Report")
    elems = _header("Dealer Report")

    headers = ["ID", "Name", "Shop", "District", "Upazila", "Phone", "Status"]
    rows = [headers]
    for d in dealers:
        rows.append([
            str(d.id), d.name, d.shop_name or "", d.district or "",
            d.upazila or "", d.phone or "",
            "Active" if d.status else "Inactive"
        ])

    elems.append(_table(rows))
    doc.build(elems)
    return path


def generate_low_stock_report(stocks, path: str, threshold: float = 10.0) -> str:
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab is not installed.")
    doc = _base_doc(path, f"Low Stock Report (≤ {threshold} bags)")
    elems = _header(f"Low Stock Report — Threshold: {threshold} bags")

    headers = ["Dealer", "Fertilizer", "Remaining Qty", "Selling ৳"]
    rows = [headers]
    for s in stocks:
        dealer_name = s.dealer.name if s.dealer else "N/A"
        fert = s.fertilizer.name if s.fertilizer else "N/A"
        rows.append([dealer_name, fert, f"{s.stock_quantity:.1f}", f"{s.selling_price:.2f}"])

    elems.append(_table(rows))
    doc.build(elems)
    return path
