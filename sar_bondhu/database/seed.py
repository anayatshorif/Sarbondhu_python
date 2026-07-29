"""
Seed the database with initial data on first run.
Creates:
  - Default admin account
  - Sample fertilizers with crop recommendations
  - Sample dealers with stock
"""
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.admin_repository import AdminRepository
from sar_bondhu.repositories.dealer_repository import DealerRepository
from sar_bondhu.repositories.fertilizer_repository import FertilizerRepository
from sar_bondhu.repositories.stock_repository import StockRepository
from sar_bondhu.repositories.crop_repository import CropRepository
from sar_bondhu.models.admin import Admin
from sar_bondhu.models.dealer import Dealer
from sar_bondhu.models.fertilizer import Fertilizer
from sar_bondhu.models.dealer_stock import DealerStock
from sar_bondhu.models.crop_recommendation import CropRecommendation
from sar_bondhu.services.auth_service import hash_password


SAMPLE_FERTILIZERS = [
    {
        "name": "Urea",
        "category": "Nitrogenous",
        "npk_ratio": "46-0-0",
        "description": "High-nitrogen fertilizer widely used in Bangladesh for paddy cultivation.",
        "usage": "Apply 250-300 kg/hectare in split doses. Best applied during tillering and panicle initiation.",
        "recommended_crops": "Rice, Wheat, Maize, Jute, Sugarcane",
        "unit_price": 22.0,
    },
    {
        "name": "TSP (Triple Super Phosphate)",
        "category": "Phosphatic",
        "npk_ratio": "0-46-0",
        "description": "Concentrated source of phosphorus. Improves root development and crop yield.",
        "usage": "Apply 150-200 kg/hectare at base dose before transplanting.",
        "recommended_crops": "Rice, Wheat, Potato, Mustard, Vegetables",
        "unit_price": 25.0,
    },
    {
        "name": "MOP (Muriate of Potash)",
        "category": "Potassic",
        "npk_ratio": "0-0-60",
        "description": "Primary potassium fertilizer. Enhances crop quality and disease resistance.",
        "usage": "Apply 80-100 kg/hectare. Split application recommended for sandy soils.",
        "recommended_crops": "Rice, Potato, Banana, Sugarcane, Tobacco",
        "unit_price": 28.0,
    },
    {
        "name": "DAP (Di-Ammonium Phosphate)",
        "category": "Mixed / Compound",
        "npk_ratio": "18-46-0",
        "description": "Highly concentrated compound fertilizer providing both nitrogen and phosphorus.",
        "usage": "Apply 100-150 kg/hectare as basal dose before sowing.",
        "recommended_crops": "Wheat, Maize, Mustard, Vegetables, Cotton",
        "unit_price": 30.0,
    },
    {
        "name": "Zinc Sulphate",
        "category": "Micronutrient",
        "npk_ratio": "0-0-0 + Zn 21%",
        "description": "Corrects zinc deficiency in soils. Essential for rice cultivation in Bangladesh.",
        "usage": "Apply 20-25 kg/hectare. Can be used as foliar spray at 0.5% solution.",
        "recommended_crops": "Rice, Wheat, Maize, Potato",
        "unit_price": 35.0,
    },
    {
        "name": "Gypsum (Calcium Sulphate)",
        "category": "Other",
        "npk_ratio": "0-0-0 + Ca 22% S 18%",
        "description": "Provides calcium and sulphur. Improves soil structure and groundnut yield.",
        "usage": "Apply 200-250 kg/hectare at land preparation or as top dressing.",
        "recommended_crops": "Groundnut, Mustard, Onion, Garlic, Vegetables",
        "unit_price": 12.0,
    },
    {
        "name": "Ammonium Sulphate",
        "category": "Nitrogenous",
        "npk_ratio": "21-0-0 + S 24%",
        "description": "Nitrogen and sulphur fertilizer. Particularly suitable for alkaline soils.",
        "usage": "Apply 200-250 kg/hectare. Suitable for top dressing.",
        "recommended_crops": "Rice, Wheat, Tea, Vegetables",
        "unit_price": 20.0,
    },
    {
        "name": "Boron Fertilizer",
        "category": "Micronutrient",
        "npk_ratio": "0-0-0 + B 10%",
        "description": "Corrects boron deficiency. Essential for fruit set and grain development.",
        "usage": "Apply 10-15 kg/hectare. Foliar spray at 0.2% solution during flowering.",
        "recommended_crops": "Mustard, Sunflower, Tomato, Cauliflower",
        "unit_price": 45.0,
    },
]

SAMPLE_DEALERS = [
    {
        "name": "Shahidul Islam",
        "username": "dealer1",
        "password": "dealer123",
        "phone": "01712345678",
        "email": "shahidul@example.com",
        "shop_name": "Green Agro Store",
        "district": "Rajshahi",
        "upazila": "Boalia",
        "address": "123 Agro Market, Rajshahi",
    },
    {
        "name": "Fatema Begum",
        "username": "dealer2",
        "password": "dealer123",
        "phone": "01812345679",
        "email": "fatema@example.com",
        "shop_name": "Shahin Fertilizer",
        "district": "Dhaka",
        "upazila": "Mirpur",
        "address": "45 Fertilizer Lane, Dhaka",
    },
    {
        "name": "Karim Molla",
        "username": "dealer3",
        "password": "dealer123",
        "phone": "01912345680",
        "email": "karim@example.com",
        "shop_name": "BD Agri Supplies",
        "district": "Chittagong",
        "upazila": "Hathazari",
        "address": "78 Agri Road, Chittagong",
    },
]

CROP_RECOMMENDATIONS = {
    "Rice": ["Urea", "TSP (Triple Super Phosphate)", "MOP (Muriate of Potash)", "Zinc Sulphate"],
    "Wheat": ["Urea", "DAP (Di-Ammonium Phosphate)", "MOP (Muriate of Potash)"],
    "Mustard": ["DAP (Di-Ammonium Phosphate)", "Gypsum (Calcium Sulphate)", "Boron Fertilizer"],
    "Potato": ["Urea", "TSP (Triple Super Phosphate)", "MOP (Muriate of Potash)"],
    "Maize": ["Urea", "DAP (Di-Ammonium Phosphate)", "Zinc Sulphate"],
    "Vegetables": ["TSP (Triple Super Phosphate)", "MOP (Muriate of Potash)", "Gypsum (Calcium Sulphate)"],
}


def seed_if_empty() -> None:
    """Run seed only if the database is empty."""
    session = get_session()
    try:
        admin_repo = AdminRepository(session)
        if admin_repo.get_by_username("admin"):
            return   # already seeded

        # ── Admin ────────────────────────────────────────────────
        admin = Admin(
            username="admin",
            password=hash_password("admin123"),
            name="System Administrator",
        )
        session.add(admin)
        session.flush()

        # ── Fertilizers ──────────────────────────────────────────
        fert_repo = FertilizerRepository(session)
        fert_map = {}   # name -> Fertilizer
        for fd in SAMPLE_FERTILIZERS:
            f = Fertilizer(
                name=fd["name"],
                category=fd["category"],
                npk_ratio=fd["npk_ratio"],
                description=fd["description"],
                usage=fd["usage"],
                recommended_crops=fd["recommended_crops"],
                unit_price=fd["unit_price"],
                status=True,
            )
            session.add(f)
            session.flush()
            fert_map[f.name] = f

        # ── Dealers ───────────────────────────────────────────────
        dealer_repo = DealerRepository(session)
        created_dealers = []
        for dd in SAMPLE_DEALERS:
            d = Dealer(
                name=dd["name"],
                username=dd["username"],
                password=hash_password(dd["password"]),
                phone=dd["phone"],
                email=dd["email"],
                shop_name=dd["shop_name"],
                district=dd["district"],
                upazila=dd["upazila"],
                address=dd["address"],
                status=True,
            )
            session.add(d)
            session.flush()
            created_dealers.append(d)

        # ── Stock ─────────────────────────────────────────────────
        # Assign first 5 fertilizers to dealer1, first 4 to dealer2, etc.
        ferts = list(fert_map.values())
        assignments = {
            0: [(ferts[i], [120, 80, 60, 45, 30][i]) for i in range(5)],
            1: [(ferts[i], [35, 50, 20, 15][i]) for i in range(4)],
            2: [(ferts[i], [90, 40, 70][i]) for i in range(3)],
        }
        for dealer_idx, stock_list in assignments.items():
            dealer = created_dealers[dealer_idx]
            for fert, qty in stock_list:
                stock = DealerStock(
                    dealer_id=dealer.id,
                    fertilizer_id=fert.id,
                    stock_quantity=float(qty),
                    selling_price=fert.unit_price + 2.0,
                )
                session.add(stock)

        # ── Crop Recommendations ──────────────────────────────────
        for crop, fert_names in CROP_RECOMMENDATIONS.items():
            for fname in fert_names:
                if fname in fert_map:
                    rec = CropRecommendation(
                        crop_name=crop,
                        fertilizer_id=fert_map[fname].id,
                    )
                    session.add(rec)

        session.commit()
        print("[SEED] Database seeded successfully.")
        print("[SEED]  Admin login: admin / admin123")
        print("[SEED]  Dealer login: dealer1 / dealer123")

    except Exception as e:
        session.rollback()
        print(f"[SEED] Error during seeding: {e}")
        raise
    finally:
        session.close()
