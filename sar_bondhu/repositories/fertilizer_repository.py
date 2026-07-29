"""Fertilizer-specific data access."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sar_bondhu.models.fertilizer import Fertilizer
from sar_bondhu.repositories.base_repository import BaseRepository


class FertilizerRepository(BaseRepository[Fertilizer]):
    def __init__(self, session: Session):
        super().__init__(session, Fertilizer)

    def get_active(self) -> List[Fertilizer]:
        return (
            self._session.query(Fertilizer)
            .filter(Fertilizer.status == True)  # noqa: E712
            .order_by(Fertilizer.name)
            .all()
        )

    def search(self, keyword: str, category: Optional[str] = None) -> List[Fertilizer]:
        q = self._session.query(Fertilizer).filter(Fertilizer.status == True)  # noqa: E712
        if keyword:
            kw = f"%{keyword}%"
            q = q.filter(
                Fertilizer.name.ilike(kw)
                | Fertilizer.category.ilike(kw)
                | Fertilizer.recommended_crops.ilike(kw)
            )
        if category and category != "All":
            q = q.filter(Fertilizer.category == category)
        return q.order_by(Fertilizer.name).all()

    def get_categories(self) -> List[str]:
        rows = (
            self._session.query(Fertilizer.category)
            .filter(Fertilizer.status == True)  # noqa: E712
            .distinct()
            .all()
        )
        return sorted([r[0] for r in rows])

    def get_by_name(self, name: str) -> Optional[Fertilizer]:
        return (
            self._session.query(Fertilizer)
            .filter(Fertilizer.name == name)
            .first()
        )
