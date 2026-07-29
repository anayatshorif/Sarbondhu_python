"""Dealer-specific data access."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sar_bondhu.models.dealer import Dealer
from sar_bondhu.repositories.base_repository import BaseRepository


class DealerRepository(BaseRepository[Dealer]):
    def __init__(self, session: Session):
        super().__init__(session, Dealer)

    def get_by_username(self, username: str) -> Optional[Dealer]:
        return (
            self._session.query(Dealer)
            .filter(Dealer.username == username)
            .first()
        )

    def get_active(self) -> List[Dealer]:
        return (
            self._session.query(Dealer)
            .filter(Dealer.status == True)  # noqa: E712
            .all()
        )

    def search(self, keyword: str) -> List[Dealer]:
        kw = f"%{keyword}%"
        return (
            self._session.query(Dealer)
            .filter(
                Dealer.name.ilike(kw)
                | Dealer.shop_name.ilike(kw)
                | Dealer.district.ilike(kw)
            )
            .all()
        )
