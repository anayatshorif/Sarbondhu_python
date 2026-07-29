"""
Stock management service.
ONLY admin may call write methods.
"""
from typing import List
from datetime import datetime
from sar_bondhu.database.connection import get_session
from sar_bondhu.models.dealer_stock import DealerStock
from sar_bondhu.repositories.stock_repository import StockRepository
from sar_bondhu.repositories.activity_repository import ActivityRepository


class StockService:

    @staticmethod
    def get_dealer_stock(dealer_id: int) -> List[DealerStock]:
        session = get_session()
        try:
            return StockRepository(session).get_by_dealer(dealer_id)
        finally:
            session.close()

    @staticmethod
    def get_dealers_for_fertilizer(fertilizer_id: int) -> List[DealerStock]:
        """Return stock rows with quantity > 0 for a given fertilizer."""
        session = get_session()
        try:
            return StockRepository(session).get_dealers_with_stock(fertilizer_id)
        finally:
            session.close()

    @staticmethod
    def get_all_stock_summary() -> List[DealerStock]:
        """Return all stock records (admin overview)."""
        session = get_session()
        try:
            return StockRepository(session).get_all_stock_summary()
        finally:
            session.close()

    @staticmethod
    def get_low_stock(threshold: float = 10.0) -> List[DealerStock]:
        session = get_session()
        try:
            return StockRepository(session).get_low_stock(threshold)
        finally:
            session.close()

    # ------------------------------------------------------------------
    # Admin-only write operations
    # ------------------------------------------------------------------

    @staticmethod
    def set_stock(
        admin_id: int,
        dealer_id: int,
        fertilizer_id: int,
        quantity: float,
        selling_price: float,
    ) -> DealerStock:
        """Assign or overwrite stock for a dealer/fertilizer pair."""
        if quantity < 0:
            raise ValueError("Stock quantity cannot be negative.")
        session = get_session()
        try:
            repo = StockRepository(session)
            act_repo = ActivityRepository(session)
            stock = repo.get_by_dealer_and_fertilizer(dealer_id, fertilizer_id)
            if stock:
                stock.stock_quantity = quantity
                stock.selling_price = selling_price
                stock.updated_at = datetime.utcnow()
            else:
                stock = DealerStock(
                    dealer_id=dealer_id,
                    fertilizer_id=fertilizer_id,
                    stock_quantity=quantity,
                    selling_price=selling_price,
                )
                session.add(stock)
            act_repo.log("admin", admin_id,
                         f"Set stock: dealer={dealer_id} fertilizer={fertilizer_id} qty={quantity}")
            session.commit()
            session.refresh(stock)
            return stock
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def adjust_stock(
        admin_id: int,
        dealer_id: int,
        fertilizer_id: int,
        delta: float,
    ) -> DealerStock:
        """Increase (delta > 0) or decrease (delta < 0) existing stock."""
        session = get_session()
        try:
            repo = StockRepository(session)
            act_repo = ActivityRepository(session)
            stock = repo.get_by_dealer_and_fertilizer(dealer_id, fertilizer_id)
            if not stock:
                raise ValueError("No stock record found for given dealer/fertilizer.")
            new_qty = stock.stock_quantity + delta
            if new_qty < 0:
                raise ValueError("Resulting stock cannot be negative.")
            stock.stock_quantity = new_qty
            stock.updated_at = datetime.utcnow()
            act_repo.log("admin", admin_id,
                         f"Adjusted stock: dealer={dealer_id} fertilizer={fertilizer_id} delta={delta}")
            session.commit()
            session.refresh(stock)
            return stock
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def total_stock() -> float:
        session = get_session()
        try:
            rows = StockRepository(session).get_all_stock_summary()
            return sum(r.stock_quantity for r in rows)
        finally:
            session.close()
