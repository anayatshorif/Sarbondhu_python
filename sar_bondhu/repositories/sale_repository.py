"""Sale-specific data access."""
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from sar_bondhu.models.sale import Sale
from sar_bondhu.repositories.base_repository import BaseRepository


class SaleRepository(BaseRepository[Sale]):
    def __init__(self, session: Session):
        super().__init__(session, Sale)

    def get_by_dealer(self, dealer_id: int) -> List[Sale]:
        return (
            self._session.query(Sale)
            .filter(Sale.dealer_id == dealer_id)
            .order_by(Sale.sale_date.desc())
            .all()
        )

    def get_today_sales(self, dealer_id: Optional[int] = None) -> List[Sale]:
        today = date.today()
        q = self._session.query(Sale).filter(
            func.date(Sale.sale_date) == today
        )
        if dealer_id:
            q = q.filter(Sale.dealer_id == dealer_id)
        return q.order_by(Sale.sale_date.desc()).all()

    def get_monthly_sales(
        self, year: int, month: int, dealer_id: Optional[int] = None
    ) -> List[Sale]:
        q = self._session.query(Sale).filter(
            func.strftime("%Y", Sale.sale_date) == str(year),
            func.strftime("%m", Sale.sale_date) == f"{month:02d}",
        )
        if dealer_id:
            q = q.filter(Sale.dealer_id == dealer_id)
        return q.order_by(Sale.sale_date.desc()).all()

    def get_by_date_range(
        self,
        start: datetime,
        end: datetime,
        dealer_id: Optional[int] = None,
    ) -> List[Sale]:
        q = self._session.query(Sale).filter(
            Sale.sale_date >= start, Sale.sale_date <= end
        )
        if dealer_id:
            q = q.filter(Sale.dealer_id == dealer_id)
        return q.order_by(Sale.sale_date.desc()).all()

    def total_revenue(self, dealer_id: Optional[int] = None) -> float:
        q = self._session.query(func.sum(Sale.total_price))
        if dealer_id:
            q = q.filter(Sale.dealer_id == dealer_id)
        result = q.scalar()
        return float(result) if result else 0.0

    def get_recent(self, limit: int = 10) -> List[Sale]:
        return (
            self._session.query(Sale)
            .order_by(Sale.sale_date.desc())
            .limit(limit)
            .all()
        )

    def last_invoice_number(self) -> Optional[str]:
        row = (
            self._session.query(Sale.invoice_no)
            .order_by(Sale.id.desc())
            .first()
        )
        return row[0] if row else None
