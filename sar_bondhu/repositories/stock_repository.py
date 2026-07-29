"""DealerStock-specific data access."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sar_bondhu.models.dealer_stock import DealerStock
from sar_bondhu.repositories.base_repository import BaseRepository


class StockRepository(BaseRepository[DealerStock]):
    def __init__(self, session: Session):
        super().__init__(session, DealerStock)

    def get_by_dealer(self, dealer_id: int) -> List[DealerStock]:
        return (
            self._session.query(DealerStock)
            .filter(DealerStock.dealer_id == dealer_id)
            .all()
        )

    def get_by_dealer_and_fertilizer(
        self, dealer_id: int, fertilizer_id: int
    ) -> Optional[DealerStock]:
        return (
            self._session.query(DealerStock)
            .filter(
                DealerStock.dealer_id == dealer_id,
                DealerStock.fertilizer_id == fertilizer_id,
            )
            .first()
        )

    def get_dealers_with_stock(self, fertilizer_id: int) -> List[DealerStock]:
        """Return stock records for a fertilizer where quantity > 0."""
        return (
            self._session.query(DealerStock)
            .filter(
                DealerStock.fertilizer_id == fertilizer_id,
                DealerStock.stock_quantity > 0,
            )
            .all()
        )

    def get_low_stock(self, threshold: float = 10.0) -> List[DealerStock]:
        return (
            self._session.query(DealerStock)
            .filter(DealerStock.stock_quantity <= threshold,
                    DealerStock.stock_quantity > 0)
            .all()
        )

    def get_all_stock_summary(self) -> List[DealerStock]:
        return self._session.query(DealerStock).all()
