# Models package — import every model so SQLAlchemy can discover them
from sar_bondhu.models.admin import Admin
from sar_bondhu.models.dealer import Dealer
from sar_bondhu.models.fertilizer import Fertilizer
from sar_bondhu.models.dealer_stock import DealerStock
from sar_bondhu.models.sale import Sale
from sar_bondhu.models.crop_recommendation import CropRecommendation
from sar_bondhu.models.activity_log import ActivityLog

__all__ = [
    "Admin", "Dealer", "Fertilizer", "DealerStock",
    "Sale", "CropRecommendation", "ActivityLog",
]
