#!/usr/bin/env python
"""
Quick test to verify SAR-BONDHU runs without errors.
"""
import sys
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

def test_imports():
    """Test that all critical modules can be imported."""
    try:
        from sar_bondhu.database.connection import init_db, get_session
        print("✓ Database connection module OK")
        
        from sar_bondhu.models import Admin, Dealer, Fertilizer
        print("✓ Models OK")
        
        from sar_bondhu.services import auth_service, fertilizer_service, stock_service
        print("✓ Services OK")
        
        from sar_bondhu.views.main_window import MainWindow
        print("✓ Main window OK")
        
        from sar_bondhu.database.seed import seed_if_empty
        print("✓ Seed module OK")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_database():
    """Test that database initialises."""
    try:
        from sar_bondhu.database.connection import init_db, get_session
        from sar_bondhu.database.seed import seed_if_empty
        
        init_db()
        print("✓ Database initialised")
        
        seed_if_empty()
        print("✓ Database seeded")
        
        session = get_session()
        count = session.query(__import__('sar_bondhu.models', fromlist=['Fertilizer']).Fertilizer).count()
        session.close()
        print(f"✓ Found {count} fertilizers in database")
        
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_stock_service():
    """Test that stock service works properly."""
    try:
        from sar_bondhu.database.connection import init_db, get_session
        from sar_bondhu.services import stock_service, dealer_service, fertilizer_service
        from sar_bondhu.database.seed import seed_if_empty
        
        init_db()
        seed_if_empty()
        
        dealers = dealer_service.DealerService.get_all()
        if not dealers:
            print("✗ No dealers found")
            return False
        
        ferts = fertilizer_service.FertilizerService.get_all()
        if not ferts:
            print("✗ No fertilizers found")
            return False
        
        # Test setting stock
        try:
            stock = stock_service.StockService.set_stock(
                admin_id=1,
                dealer_id=dealers[0].id,
                fertilizer_id=ferts[0].id,
                quantity=100.0,
                selling_price=25.0,
            )
            print(f"✓ Stock set successfully: {stock.stock_quantity} bags")
        except Exception as e:
            print(f"✗ Stock set failed: {e}")
            return False
        
        # Test getting dealer stock
        stocks = stock_service.StockService.get_dealer_stock(dealers[0].id)
        print(f"✓ Retrieved {len(stocks)} stock records for dealer")
        
        # Test adjusting stock
        try:
            adjusted = stock_service.StockService.adjust_stock(
                admin_id=1,
                dealer_id=dealers[0].id,
                fertilizer_id=ferts[0].id,
                delta=-10.0,
            )
            print(f"✓ Stock adjusted: new qty = {adjusted.stock_quantity} bags")
        except Exception as e:
            print(f"✗ Stock adjust failed: {e}")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Stock service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*60)
    print("SAR-BONDHU APPLICATION TEST")
    print("="*60 + "\n")
    
    print("[1/3] Testing imports...")
    if not test_imports():
        print("\n❌ FAILED: Import test failed")
        return 1
    
    print("\n[2/3] Testing database...")
    if not test_database():
        print("\n❌ FAILED: Database test failed")
        return 1
    
    print("\n[3/3] Testing stock service...")
    if not test_stock_service():
        print("\n❌ FAILED: Stock service test failed")
        return 1
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED - Application is ready to run!")
    print("="*60)
    print("\nRun the application with: python app.py\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
