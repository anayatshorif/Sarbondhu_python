#!/usr/bin/env python
"""
View SAR-BONDHU database contents in a friendly format.
Run with: python view_database.py
"""
import sys
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from sar_bondhu.database.connection import get_session
from sar_bondhu.models import Admin, Dealer, Fertilizer, DealerStock, Sale, CropRecommendation

def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")

def view_admins():
    """Display all admin accounts."""
    print_section("ADMIN ACCOUNTS")
    session = get_session()
    try:
        admins = session.query(Admin).all()
        if not admins:
            print("No admins found.")
            return
        for admin in admins:
            print(f"ID: {admin.id}")
            print(f"Username: {admin.username}")
            print(f"Name: {admin.name}")
            print(f"Created: {admin.created_at}")
            print("-" * 70)
    finally:
        session.close()

def view_dealers():
    """Display all dealers."""
    print_section("DEALERS")
    session = get_session()
    try:
        dealers = session.query(Dealer).all()
        if not dealers:
            print("No dealers found.")
            return
        for dealer in dealers:
            status = "ACTIVE" if dealer.status else "INACTIVE"
            print(f"ID: {dealer.id}")
            print(f"Name: {dealer.name}")
            print(f"Username: {dealer.username}")
            print(f"Shop: {dealer.shop_name}")
            print(f"Location: {dealer.upazila}, {dealer.district}")
            print(f"Phone: {dealer.phone}")
            print(f"Email: {dealer.email}")
            print(f"Status: {status}")
            print(f"Created: {dealer.created_at}")
            print("-" * 70)
    finally:
        session.close()

def view_fertilizers():
    """Display all fertilizers."""
    print_section("FERTILIZERS")
    session = get_session()
    try:
        fertilizers = session.query(Fertilizer).all()
        if not fertilizers:
            print("No fertilizers found.")
            return
        for fert in fertilizers:
            status = "ACTIVE" if fert.status else "INACTIVE"
            print(f"ID: {fert.id}")
            print(f"Name: {fert.name}")
            print(f"Category: {fert.category}")
            print(f"NPK Ratio: {fert.npk_ratio}")
            print(f"Price: TK {fert.unit_price:.2f} / kg")
            print(f"Status: {status}")
            print(f"Created: {fert.created_at}")
            print("-" * 70)
    finally:
        session.close()

def view_stock():
    """Display all dealer stock."""
    print_section("DEALER STOCK")
    session = get_session()
    try:
        stocks = session.query(DealerStock).all()
        if not stocks:
            print("No stock records found.")
            return
        for stock in stocks:
            dealer = stock.dealer
            fert = stock.fertilizer
            qty_color = "GREEN" if stock.stock_quantity > 10 else "YELLOW" if stock.stock_quantity > 0 else "RED"
            print(f"ID: {stock.id}")
            print(f"Dealer: {dealer.name if dealer else 'N/A'} (ID: {stock.dealer_id})")
            print(f"Fertilizer: {fert.name if fert else 'N/A'} (ID: {stock.fertilizer_id})")
            print(f"Quantity: [{qty_color}] {stock.stock_quantity:.1f} bags")
            print(f"Selling Price: TK {stock.selling_price:.2f} / kg")
            print(f"Updated: {stock.updated_at}")
            print("-" * 70)
    finally:
        session.close()

def view_sales():
    """Display recent sales."""
    print_section("RECENT SALES (Latest 20)")
    session = get_session()
    try:
        sales = session.query(Sale).order_by(Sale.sale_date.desc()).limit(20).all()
        if not sales:
            print("No sales found.")
            return
        for sale in sales:
            dealer = sale.dealer
            fert = sale.fertilizer
            print(f"Invoice: {sale.invoice_no}")
            print(f"Dealer: {dealer.name if dealer else 'N/A'}")
            print(f"Fertilizer: {fert.name if fert else 'N/A'}")
            print(f"Quantity: {sale.quantity:.1f} bags")
            print(f"Unit Price: TK {sale.unit_price:.2f}")
            print(f"Total: TK {sale.total_price:.2f}")
            print(f"Customer: {sale.customer_name or '(not provided)'}")
            print(f"Date: {sale.sale_date}")
            print("-" * 70)
    finally:
        session.close()

def view_crop_recs():
    """Display crop recommendations."""
    print_section("CROP RECOMMENDATIONS")
    session = get_session()
    try:
        recs = session.query(CropRecommendation).all()
        if not recs:
            print("No crop recommendations found.")
            return
        for rec in recs:
            fert = rec.fertilizer
            print(f"ID: {rec.id}")
            print(f"Crop: {rec.crop_name}")
            print(f"Fertilizer: {fert.name if fert else 'N/A'}")
            print("-" * 70)
    finally:
        session.close()

def view_statistics():
    """Display database statistics."""
    print_section("DATABASE STATISTICS")
    session = get_session()
    try:
        admin_count = session.query(Admin).count()
        dealer_count = session.query(Dealer).count()
        fert_count = session.query(Fertilizer).count()
        stock_count = session.query(DealerStock).count()
        sale_count = session.query(Sale).count()
        crop_count = session.query(CropRecommendation).count()
        
        total_stock_qty = session.query(DealerStock).all()
        total_qty = sum(s.stock_quantity for s in total_stock_qty)
        
        total_sales = session.query(Sale).all()
        total_revenue = sum(s.total_price for s in total_sales)
        
        print(f"Admins: {admin_count}")
        print(f"Dealers: {dealer_count}")
        print(f"Fertilizers: {fert_count}")
        print(f"Stock Records: {stock_count}")
        print(f"Sales: {sale_count}")
        print(f"Crop Recommendations: {crop_count}")
        print(f"\nTotal Stock Available: {total_qty:.1f} bags")
        print(f"Total Revenue: TK {total_revenue:,.2f}")
    finally:
        session.close()

def main():
    print("\n" + "="*70)
    print("  SAR-BONDHU DATABASE VIEWER")
    print("="*70)
    
    # Show statistics first
    view_statistics()
    
    # Show all data
    view_admins()
    view_dealers()
    view_fertilizers()
    view_stock()
    view_crop_recs()
    view_sales()
    
    print("\n" + "="*70)
    print("  DATABASE VIEW COMPLETE")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
