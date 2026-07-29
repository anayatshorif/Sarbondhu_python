"""CSV export helpers."""
import csv
from typing import List


def export_sales_csv(sales, path: str) -> str:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Invoice", "Date", "Dealer", "Fertilizer",
            "Quantity", "Unit Price", "Total Price", "Customer Name", "Customer Phone"
        ])
        for s in sales:
            writer.writerow([
                s.invoice_no,
                s.sale_date.strftime("%Y-%m-%d %H:%M") if s.sale_date else "",
                s.dealer.name if s.dealer else "",
                s.fertilizer.name if s.fertilizer else "",
                s.quantity,
                s.unit_price,
                s.total_price,
                s.customer_name or "",
                s.customer_phone or "",
            ])
    return path


def export_stock_csv(stocks, path: str) -> str:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Dealer ID", "Dealer Name", "Shop Name", "District", "Upazila",
            "Fertilizer", "Stock Qty", "Selling Price", "Updated At"
        ])
        for s in stocks:
            writer.writerow([
                s.dealer_id,
                s.dealer.name if s.dealer else "",
                s.dealer.shop_name if s.dealer else "",
                s.dealer.district if s.dealer else "",
                s.dealer.upazila if s.dealer else "",
                s.fertilizer.name if s.fertilizer else "",
                s.stock_quantity,
                s.selling_price,
                s.updated_at.strftime("%Y-%m-%d %H:%M") if s.updated_at else "",
            ])
    return path


def export_dealers_csv(dealers, path: str) -> str:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "ID", "Name", "Username", "Phone", "Email",
            "Shop Name", "District", "Upazila", "Address", "Status", "Created At"
        ])
        for d in dealers:
            writer.writerow([
                d.id, d.name, d.username, d.phone or "", d.email or "",
                d.shop_name or "", d.district or "", d.upazila or "",
                d.address or "", "Active" if d.status else "Inactive",
                d.created_at.strftime("%Y-%m-%d") if d.created_at else "",
            ])
    return path


def export_fertilizers_csv(fertilizers, path: str) -> str:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "ID", "Name", "Category", "NPK Ratio", "Unit Price",
            "Recommended Crops", "Status"
        ])
        for fert in fertilizers:
            writer.writerow([
                fert.id, fert.name, fert.category, fert.npk_ratio or "",
                fert.unit_price, fert.recommended_crops or "",
                "Active" if fert.status else "Inactive",
            ])
    return path
