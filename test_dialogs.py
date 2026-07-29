#!/usr/bin/env python3
"""
Test UI Dialogs for Admin Stock Management
Verifies that SetStockDialog and dialogs properly load dealer/fertilizer data.
"""
import sys
from PySide6.QtWidgets import QApplication
from sar_bondhu.database.connection import init_db, get_session
from sar_bondhu.database.seed import seed_if_empty
from sar_bondhu.services.dealer_service import DealerService
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.views.admin.stock_management import SetStockDialog, AdjustStockDialog
from sar_bondhu.repositories.stock_repository import StockRepository


def test_services():
    """Test that services can load data properly."""
    print("\n" + "="*60)
    print("TEST 1: Service Data Loading")
    print("="*60)
    
    try:
        dealers = DealerService.get_active()
        print(f"✓ Loaded {len(dealers)} active dealers")
        for d in dealers:
            print(f"  - {d.id}: {d.name} ({d.shop_name})")
        
        fertilizers = FertilizerService.get_all_active()
        print(f"✓ Loaded {len(fertilizers)} active fertilizers")
        for f in fertilizers:
            print(f"  - {f.id}: {f.name}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_set_stock_dialog():
    """Test SetStockDialog initialization and data loading."""
    print("\n" + "="*60)
    print("TEST 2: SetStockDialog UI Initialization")
    print("="*60)
    
    try:
        dlg = SetStockDialog()
        
        # Check if dealer combobox has items
        dealer_count = dlg._dealer_cb.count()
        print(f"✓ Dealer ComboBox: {dealer_count} items")
        if dealer_count > 0:
            for i in range(dealer_count):
                text = dlg._dealer_cb.itemText(i)
                data = dlg._dealer_cb.itemData(i)
                print(f"  - [{i}] {text} (ID: {data})")
        else:
            print("  ✗ WARNING: No dealers in dropdown!")
        
        # Check if fertilizer combobox has items
        fert_count = dlg._fert_cb.count()
        print(f"✓ Fertilizer ComboBox: {fert_count} items")
        if fert_count > 0:
            for i in range(min(3, fert_count)):  # Show first 3
                text = dlg._fert_cb.itemText(i)
                data = dlg._fert_cb.itemData(i)
                print(f"  - [{i}] {text} (ID: {data})")
            if fert_count > 3:
                print(f"  ... and {fert_count - 3} more")
        else:
            print("  ✗ WARNING: No fertilizers in dropdown!")
        
        return dealer_count > 0 and fert_count > 0
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_adjust_stock_dialog():
    """Test AdjustStockDialog with actual stock record."""
    print("\n" + "="*60)
    print("TEST 3: AdjustStockDialog with Stock Record")
    print("="*60)
    
    try:
        session = get_session()
        try:
            stocks = StockRepository(session).get_all_stock_summary()
            if not stocks:
                print("✗ No stock records found in database")
                return False
            
            stock = stocks[0]
            print(f"✓ Found stock record:")
            print(f"  - Dealer: {stock.dealer.name if stock.dealer else 'N/A'}")
            print(f"  - Fertilizer: {stock.fertilizer.name if stock.fertilizer else 'N/A'}")
            print(f"  - Quantity: {stock.stock_quantity} bags")
            
            dlg = AdjustStockDialog(stock)
            print(f"✓ AdjustStockDialog created successfully")
            return True
        finally:
            session.close()
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*60)
    print("SAR-BONDHU DIALOG TEST SUITE")
    print("="*60)
    
    # Initialize database
    print("\nInitializing database...")
    init_db()
    seed_if_empty()
    print("✓ Database ready")
    
    # Create Qt application (required for UI widgets)
    app = QApplication(sys.argv)
    
    results = []
    results.append(("Service Data Loading", test_services()))
    results.append(("SetStockDialog", test_set_stock_dialog()))
    results.append(("AdjustStockDialog", test_adjust_stock_dialog()))
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(r for _, r in results)
    print("="*60)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
