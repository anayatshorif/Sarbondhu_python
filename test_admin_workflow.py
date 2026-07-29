#!/usr/bin/env python3
"""
Comprehensive test of Admin Workflow
Tests: Login → Fertilizer Management → Stock Management
"""
import sys
from PySide6.QtWidgets import QApplication
from sar_bondhu.database.connection import init_db, get_session
from sar_bondhu.database.seed import seed_if_empty
from sar_bondhu.auth.session import Session
from sar_bondhu.services.fertilizer_service import FertilizerService
from sar_bondhu.services.stock_service import StockService
from sar_bondhu.services.auth_service import verify_password


def test_admin_login():
    """Test admin authentication."""
    print("\n" + "="*60)
    print("TEST 1: Admin Login")
    print("="*60)
    
    try:
        from sar_bondhu.services.auth_service import AuthService
        user = AuthService.authenticate_admin("admin", "admin123")
        if user:
            Session.login(user, "admin")
            print(f"✓ Admin login successful: {user.name}")
            print(f"  Session user_id: {Session.user_id()}")
            print(f"  Session user_name: {Session.user_name()}")
            print(f"  Session role: {Session.role()}")
            return True
        else:
            print("✗ Admin login failed")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fertilizer_crud():
    """Test Fertilizer CRUD operations."""
    print("\n" + "="*60)
    print("TEST 2: Fertilizer CRUD Operations")
    print("="*60)
    
    try:
        # CREATE
        print("\n[CREATE] Adding new fertilizer...")
        new_fert = FertilizerService.create(
            name="Test Fertilizer XYZ",
            category="Nitrogenous",
            npk_ratio="45-0-0",
            description="Test description",
            usage="Test usage",
            recommended_crops="Rice, Wheat",
            unit_price=25.5,
            status=True
        )
        print(f"✓ Created fertilizer: {new_fert.name} (ID: {new_fert.id})")
        fert_id = new_fert.id
        
        # READ
        print("\n[READ] Fetching fertilizer...")
        fert = FertilizerService.get_by_id(fert_id)
        if fert:
            print(f"✓ Retrieved: {fert.name}")
            print(f"  Category: {fert.category}")
            print(f"  NPK Ratio: {fert.npk_ratio}")
            print(f"  Price: ৳ {fert.unit_price}")
        else:
            print("✗ Fertilizer not found")
            return False
        
        # UPDATE
        print("\n[UPDATE] Updating fertilizer...")
        success = FertilizerService.update(
            fert_id,
            name="Test Fertilizer Updated",
            category="Phosphatic",
            npk_ratio="0-46-0",
            description="Updated description",
            usage="Updated usage",
            recommended_crops="Wheat, Maize",
            unit_price=28.0,
            status=True
        )
        if success:
            print("✓ Fertilizer updated")
            fert = FertilizerService.get_by_id(fert_id)
            print(f"  New name: {fert.name}")
            print(f"  New price: ৳ {fert.unit_price}")
        else:
            print("✗ Update failed")
            return False
        
        # DELETE
        print("\n[DELETE] Deleting fertilizer...")
        success = FertilizerService.delete(fert_id)
        if success:
            print("✓ Fertilizer deleted")
            fert = FertilizerService.get_by_id(fert_id)
            if fert is None:
                print("✓ Confirmed: Fertilizer no longer exists")
            else:
                print("✗ Fertilizer still exists after delete!")
                return False
        else:
            print("✗ Delete failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_stock_operations():
    """Test Stock Management operations."""
    print("\n" + "="*60)
    print("TEST 3: Stock Management Operations")
    print("="*60)
    
    try:
        from sar_bondhu.repositories.stock_repository import StockRepository
        
        # GET REFERENCE DATA
        dealers = list(FertilizerService.get_all_active())
        session = get_session()
        try:
            existing_stocks = StockRepository(session).get_all_stock_summary()
        finally:
            session.close()
        
        if not dealers:
            print("✗ No dealers available")
            return False
        
        if not existing_stocks:
            print("✗ No stock records available")
            return False
        
        dealer = existing_stocks[0].dealer
        fert = existing_stocks[0].fertilizer
        old_qty = existing_stocks[0].stock_quantity
        
        print(f"\n[SET] Setting stock for {dealer.name} / {fert.name}...")
        StockService.set_stock(
            admin_id=Session.user_id(),
            dealer_id=dealer.id,
            fertilizer_id=fert.id,
            quantity=150.0,
            selling_price=30.0
        )
        print(f"✓ Stock set to 150 bags at ৳ 30/kg")
        
        print(f"\n[ADJUST] Adjusting stock (add 25 bags)...")
        StockService.adjust_stock(
            admin_id=Session.user_id(),
            dealer_id=dealer.id,
            fertilizer_id=fert.id,
            delta=25.0
        )
        print(f"✓ Stock increased by 25 bags")
        
        print(f"\n[ADJUST] Adjusting stock (subtract 30 bags)...")
        StockService.adjust_stock(
            admin_id=Session.user_id(),
            dealer_id=dealer.id,
            fertilizer_id=fert.id,
            delta=-30.0
        )
        print(f"✓ Stock decreased by 30 bags")
        
        # Verify final state
        session = get_session()
        try:
            stock_record = StockRepository(session).get_stock(dealer.id, fert.id)
            if stock_record:
                expected_qty = 150.0 + 25.0 - 30.0
                print(f"\n✓ Final stock: {stock_record.stock_quantity} bags (expected: {expected_qty})")
                if abs(stock_record.stock_quantity - expected_qty) < 0.01:
                    print("✓ Stock calculations verified!")
                    return True
                else:
                    print(f"✗ Stock mismatch: got {stock_record.stock_quantity}, expected {expected_qty}")
                    return False
            else:
                print("✗ Stock record not found")
                return False
        finally:
            session.close()
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*60)
    print("SAR-BONDHU ADMIN WORKFLOW TEST")
    print("="*60)
    
    # Initialize database
    print("\nInitializing database...")
    init_db()
    seed_if_empty()
    print("✓ Database ready")
    
    # Create Qt application (required for UI widgets)
    app = QApplication(sys.argv)
    
    results = []
    results.append(("Admin Login", test_admin_login()))
    if results[0][1]:  # Only continue if login succeeded
        results.append(("Fertilizer CRUD", test_fertilizer_crud()))
        results.append(("Stock Management", test_stock_operations()))
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(r for _, r in results)
    print("="*60)
    if all_passed:
        print("✅ ALL ADMIN WORKFLOW TESTS PASSED")
        print("✅ Admin can:")
        print("   - Login successfully")
        print("   - Create, Read, Update, Delete fertilizers")
        print("   - Set and adjust dealer stock")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*60)
    
    Session.logout()  # Clean up
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
