"""
Sale service — dealer creates sales, stock is automatically reduced.
"""
from datetime import datetime
from typing import List, Optional
from sar_bondhu.database.connection import get_session
from sar_bondhu.models.sale import Sale
from sar_bondhu.repositories.sale_repository import SaleRepository
from sar_bondhu.repositories.stock_repository import StockRepository
from sar_bondhu.repositories.activity_repository import ActivityRepository


def _generate_invoice(session) -> str:
    """Generate next sequential invoice number like SB-20240725-0001."""
    repo = SaleRepository(session)
    last = repo.last_invoice_number()
    today_str = datetime.utcnow().strftime("%Y%m%d")
    if last:
        try:
            parts = last.rsplit("-", 1)
            seq = int(parts[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1
    return f"SB-{today_str}-{seq:04d}"


class SaleService:

    @staticmethod
    def create_sale(
        dealer_id: int,
        fertilizer_id: int,
        quantity: float,
        customer_name: Optional[str] = None,
        customer_phone: Optional[str] = None,
    ) -> Sale:
        """
        Create a sale record and reduce dealer stock atomically.
        Raises ValueError if insufficient stock.
        """
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        session = get_session()
        try:
            stock_repo = StockRepository(session)
            sale_repo = SaleRepository(session)
            act_repo = ActivityRepository(session)

            stock = stock_repo.get_by_dealer_and_fertilizer(dealer_id, fertilizer_id)
            if not stock:
                raise ValueError("No stock record found for this fertilizer.")
            if stock.stock_quantity < quantity:
                raise ValueError(
                    f"Insufficient Stock. Available: {stock.stock_quantity:.2f}, "
                    f"Requested: {quantity:.2f}"
                )

            unit_price = stock.selling_price
            total = unit_price * quantity

            invoice_no = _generate_invoice(session)

            sale = Sale(
                invoice_no=invoice_no,
                dealer_id=dealer_id,
                fertilizer_id=fertilizer_id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total,
                customer_name=customer_name or "",
                customer_phone=customer_phone or "",
                sale_date=datetime.utcnow(),
            )
            session.add(sale)

            # Reduce stock — guaranteed non-negative by check above
            stock.stock_quantity -= quantity
            stock.updated_at = datetime.utcnow()

            act_repo.log(
                "dealer", dealer_id,
                f"Sale {invoice_no}: fertilizer={fertilizer_id} qty={quantity}"
            )
            session.commit()
            session.refresh(sale)
            return sale
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def get_dealer_sales(dealer_id: int) -> List[Sale]:
        session = get_session()
        try:
            return SaleRepository(session).get_by_dealer(dealer_id)
        finally:
            session.close()

    @staticmethod
    def get_today_sales(dealer_id: Optional[int] = None) -> List[Sale]:
        session = get_session()
        try:
            return SaleRepository(session).get_today_sales(dealer_id)
        finally:
            session.close()

    @staticmethod
    def get_monthly_sales(
        year: int, month: int, dealer_id: Optional[int] = None
    ) -> List[Sale]:
        session = get_session()
        try:
            return SaleRepository(session).get_monthly_sales(year, month, dealer_id)
        finally:
            session.close()

    @staticmethod
    def get_by_date_range(
        start: datetime, end: datetime, dealer_id: Optional[int] = None
    ) -> List[Sale]:
        session = get_session()
        try:
            return SaleRepository(session).get_by_date_range(start, end, dealer_id)
        finally:
            session.close()

    @staticmethod
    def get_total_sales_count() -> int:
        session = get_session()
        try:
            return session.query(Sale).count()
        finally:
            session.close()

    @staticmethod
    def get_recent(limit: int = 10) -> List[Sale]:
        session = get_session()
        try:
            return SaleRepository(session).get_recent(limit)
        finally:
            session.close()
