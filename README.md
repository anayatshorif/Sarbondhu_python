# 🌾 SAR-BONDHU – Fertilizer Database & Online Tracking System

A professional desktop application built with **Python**, **PySide6 (Qt)**, and **SQLite** for fertilizer inventory management and sales tracking in Bangladesh.

**Status:** ✅ FULLY FUNCTIONAL (Phase 1-4 Complete)
- Public Home Page ✓
- Responsive UI ✓
- Admin Stock Management ✓
- Dealer Sales System ✓
- Reports & Analytics ✓

## 🎯 Overview

SAR-BONDHU is designed for three user types:
1. **Farmers** – Browse fertilizers, view dealers, and crop recommendations (no login required)
2. **Dealers** – Manage stock, process sales, and track transaction history (login required)
3. **Admin/Authority** – Full control over fertilizers, dealers, stock allocation, and reporting

## 📋 Features

### Public (Farmer) Features
- Browse all fertilizers in a modern card-based grid layout
- Search fertilizers by name, category, or crop
- Filter by fertilizer category
- View detailed fertilizer information (NPK ratio, description, usage, suitable crops)
- See available dealers with current stock and prices for each fertilizer
- Access crop recommendation engine to find suitable fertilizers for specific crops

### Dealer Features
- Login with username and password (bcrypt-hashed)
- Dashboard with current stock summary, today's sales, and monthly statistics
- Create new sales transactions (auto-deducts from stock)
- View complete sales history with search and filtering
- Profile management with password change capability
- Sales are automatically logged with invoice numbers

### Admin Features
- Comprehensive dashboard with key metrics and activity monitoring
- **Fertilizer Management**: Add, edit, delete, activate/deactivate fertilizers
- **Dealer Management**: Create dealers, edit profiles, reset passwords, activate/deactivate accounts
- **Stock Management**: Assign stock to dealers, adjust quantities, set selling prices
- **Reports & Analytics**: Generate sales, stock, dealer, and low-stock reports in PDF/CSV formats
- **Crop Recommendations**: Manage crop-to-fertilizer associations
- **Activity Logging**: Complete audit trail of all user actions

## 🏗️ Architecture

The application follows **clean architecture** with strict separation of concerns:

```
sar_bondhu/
├── app.py                      # Main entry point
├── database/
│   ├── connection.py           # SQLAlchemy setup, session factory
│   └── seed.py                 # Initial data seeding
├── models/
│   ├── admin.py
│   ├── dealer.py
│   ├── fertilizer.py
│   ├── dealer_stock.py
│   ├── sale.py
│   ├── crop_recommendation.py
│   └── activity_log.py
├── repositories/               # Data access layer
│   ├── base_repository.py
│   ├── admin_repository.py
│   ├── dealer_repository.py
│   ├── fertilizer_repository.py
│   ├── stock_repository.py
│   ├── sale_repository.py
│   ├── crop_repository.py
│   └── activity_repository.py
├── services/                   # Business logic layer
│   ├── auth_service.py
│   ├── fertilizer_service.py
│   ├── dealer_service.py
│   ├── stock_service.py
│   ├── sale_service.py
│   └── crop_service.py
├── views/                      # UI layer (PySide6)
│   ├── main_window.py          # Root application window
│   ├── home_view.py            # Public fertilizer catalog
│   ├── fertilizer_detail_view.py
│   ├── crop_recommendation_view.py
│   ├── admin/                  # Admin dashboard & pages
│   │   ├── admin_window.py
│   │   ├── dashboard.py
│   │   ├── fertilizer_management.py
│   │   ├── dealer_management.py
│   │   ├── stock_management.py
│   │   ├── reports_view.py
│   │   ├── crop_admin_view.py
│   │   └── activity_view.py
│   └── dealer/                 # Dealer dashboard & pages
│       ├── dealer_window.py
│       ├── dealer_dashboard.py
│       ├── sales_view.py
│       ├── sales_history_view.py
│       └── profile_view.py
├── widgets/                    # Reusable UI components
│   ├── stat_card.py
│   ├── fertilizer_card.py
│   └── login_dialog.py
├── auth/
│   └── session.py              # In-process session management
├── utils/
│   ├── styles.py               # Global stylesheet & colors
│   ├── validators.py           # Input validation helpers
│   └── helpers.py              # Formatting utilities
└── reports/
    ├── pdf_report.py           # PDF generation (ReportLab)
    └── csv_report.py           # CSV export
```

## 🗄️ Database Schema

**SQLite database** with the following tables:

- **admins**: Administrator accounts
- **dealers**: Dealer profiles and authentication
- **fertilizers**: Product master data
- **dealer_stock**: Stock allocation and quantity tracking per dealer
- **sales**: Transaction records (immutable)
- **crop_recommendations**: Crop-to-fertilizer relationships
- **activity_logs**: Audit trail

Foreign keys are enforced. Stock quantities are always non-negative.

## 🔐 Security Features

- **Password Hashing**: bcrypt-based password hashing with automatic salting
- **Role-Based Access**: Strict separation between farmer, dealer, and admin views
- **Session Management**: In-memory session tracking
- **Input Validation**: Comprehensive validation on all user inputs (email, phone, numbers)
- **Audit Logging**: All admin and dealer actions are logged with timestamp and user ID
- **Immutable Sales**: Sales records cannot be modified after creation

## 🚀 Installation & Setup

### Prerequisites
- **Python 3.12+**
- **pip** (Python package manager)

### Install Dependencies

```bash
cd e:\Sarbondhu
pip install -r requirements.txt
```

This installs:
- `PySide6>=6.6.0` – Qt framework for desktop UI
- `SQLAlchemy>=2.0.0` – ORM for database access
- `bcrypt>=4.0.0` – Password hashing
- `reportlab>=4.0.0` – PDF report generation

### Run the Application

```bash
python app.py
```

The application will:
1. Initialise the SQLite database (created in `data/sarbondhu.db`)
2. Seed sample data on first run
3. Display a splash screen
4. Launch the main window to the public home page

### Default Login Credentials (Seeded)

**Admin:**
- Username: `admin`
- Password: `admin123`

**Dealer Examples:**
- Username: `dealer1` / Password: `dealer123` (Green Agro Store, Rajshahi)
- Username: `dealer2` / Password: `dealer123` (Shahin Fertilizer, Dhaka)
- Username: `dealer3` / Password: `dealer123` (BD Agri Supplies, Chittagong)

## 🎨 User Interface

### Design Principles
- **Professional Government Dashboard** – Clean, formal aesthetic with green government branding
- **Responsive Layout** – Works seamlessly on different screen sizes (1100px minimum width)
- **Intuitive Navigation** – Sidebar navigation for admin/dealer panels, top navbar for public views
- **Color Palette**:
  - Primary: `#2E7D32` (Forest Green)
  - Dark: `#1B5E20` (Deep Green)
  - Accent: `#81C784` (Light Green)
  - Background: `#F5F5F5` (Light Gray)

### Navigation Flow

**Public Area:**
1. Home Page → Fertilizer Grid with search/filter
2. Fertilizer Detail → Full information + dealer list
3. Crop Recommendations → Select crop, view recommended fertilizers

**Dealer Panel (after login):**
- Dashboard → Stock summary, today/monthly sales overview
- New Sale → Create sales transactions (auto-deducts stock)
- Sales History → Search and filter past transactions
- Profile → View account details and change password

**Admin Panel (after login):**
- Dashboard → Key metrics, activity log, low stock alerts
- Fertilizers → CRUD operations on fertilizer master data
- Dealers → Create/edit/deactivate dealers, reset passwords
- Stock → Assign stock to dealers, adjust quantities
- Reports → Generate PDF/CSV reports for sales, stock, dealers
- Crop Recs → Manage crop recommendations
- Activity Log → Audit trail of all actions

## 💼 Key Business Logic

### Sales Processing
```python
SaleService.create_sale(dealer_id, fertilizer_id, quantity)
# 1. Validates sufficient stock available
# 2. Creates Sale record with auto-generated invoice
# 3. Deducts quantity from DealerStock
# 4. Logs activity
# 5. Returns sale record
# Stock can NEVER go negative
```

### Stock Management
```python
# Only Admin can manage stock
StockService.set_stock(admin_id, dealer_id, fertilizer_id, quantity, selling_price)
# Sets stock to exact quantity (creates or overwrites)

StockService.adjust_stock(admin_id, dealer_id, fertilizer_id, delta)
# Adjusts by delta (can be positive or negative, but resulting qty must be >= 0)
```

### Dealer Limitations
- **Cannot** add/edit fertilizers
- **Cannot** manage their own stock
- **Cannot** add other dealers
- **Can** only create sales (which auto-deducts their stock)
- **Can** view their own sales history and profile

## 📊 Reports

### Supported Report Types
1. **Sales Report** – Date range, dealer filter, exportable as PDF/CSV
2. **Stock Report** – Current inventory by dealer
3. **Dealer Report** – All active/inactive dealers with contact info
4. **Low Stock Report** – Flagged stock items below threshold
5. **Inventory Report** – Comprehensive stock snapshot

Reports can be exported in:
- **PDF** (ReportLab-generated, styled tables with branding)
- **CSV** (UTF-8 encoded, Excel-compatible)

## 🔄 Workflow Examples

### Farmer Workflow
1. Launch app → lands on Home page
2. Browse fertilizers in grid (4 columns)
3. Search "Urea" or filter by "Nitrogenous"
4. Click "View Details" on a card
5. See NPK, price, description, usage
6. See list of dealers with current stock and prices
7. Go to Crop Recommendations, select "Rice"
8. See all recommended fertilizers for rice cultivation

### Dealer Workflow
1. Click "Dealer Login" on home page
2. Enter username/password
3. Dashboard shows current stock, today's sales count
4. Click "New Sale"
5. Select fertilizer, enter quantity, optional customer info
6. Click "Complete Sale"
7. Stock auto-deducts, invoice generated
8. View Sales History to search past transactions
9. Go to Profile to change password
10. Logout to return to home

### Admin Workflow
1. Click "Admin Login"
2. Dashboard shows metrics: total fertilizers, dealers, sales, stock
3. Go to Fertilizers → Add new or edit existing
4. Go to Dealers → Create new dealer account
5. Go to Stock → Assign fertilizer stock to dealer with selling price
6. Go to Reports → Generate sales report for this month, export as PDF
7. Go to Activity Log → See all user actions for audit
8. Logout

## 🛠️ Development & Customization

### Adding a New Admin View

1. Create file `sar_bondhu/views/admin/my_feature.py`:
```python
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class MyFeatureView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Your content here"))
    
    def refresh(self):
        # Reload data
        pass
```

2. Add to `AdminWindow.NAV_ITEMS` in `admin_window.py`:
```python
NAV_ITEMS = [
    ("🏠  Dashboard", "dashboard"),
    ("🌿  Fertilizers", "fertilizers"),
    # ... existing items ...
    ("🎯  My Feature", "my_feature"),
]
```

3. Add case in `_get_page()`:
```python
elif key == "my_feature":
    from sar_bondhu.views.admin.my_feature import MyFeatureView
    self._pages[key] = MyFeatureView()
```

### Adding Fields to Database

1. Edit the relevant model in `sar_bondhu/models/` (e.g., `dealer.py`)
2. Add SQLAlchemy column
3. Delete `data/sarbondhu.db` to reset database
4. Restart application (will re-seed with new schema)

### Modifying Stylesheet

Edit `sar_bondhu/utils/styles.py`:
- Change colour constants at top
- Modify `APP_STYLESHEET` for global styles
- Override specific component styles

## 📝 Testing

The application includes comprehensive input validation:
- Email format validation
- Phone number validation (Bangladeshi format)
- Non-negative numbers
- Non-empty required fields
- Stock quantity integrity

Try invalid inputs in forms to see validation feedback.

## 🐛 Troubleshooting

**Application won't start:**
- Ensure Python 3.12+ is installed: `python --version`
- Verify all dependencies: `pip list | findstr PySide6`
- Check database permissions on `data/` directory

**Database errors:**
- Delete `data/sarbondhu.db` and restart (will reseed)
- Check file permissions in project directory

**Login fails:**
- Verify username/password match credentials in database
- Default credentials: admin/admin123, dealer1/dealer123

## 📄 License & Ownership

This system is developed for the Bangladesh Department of Agriculture. All data and user accounts are stored locally in SQLite.

## 🚀 Future Enhancements

Potential additions for Phase 5:
- Multi-user concurrent sales (transaction locking)
- Dealer-to-dealer stock transfer requests
- Mobile app companion (Flutter/React Native)
- Cloud synchronization (optional)
- Advanced analytics & dashboards
- Email notifications for low stock alerts
- Batch import/export for admin

---

**Version**: 1.0.0  
**Last Updated**: July 2026  
**Contact**: Bangladesh Department of Agriculture
