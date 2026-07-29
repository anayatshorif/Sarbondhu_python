"""Business logic for fertilizer management."""
from typing import List, Optional
from sar_bondhu.database.connection import get_session
from sar_bondhu.models.fertilizer import Fertilizer
from sar_bondhu.repositories.fertilizer_repository import FertilizerRepository
from sar_bondhu.repositories.crop_repository import CropRepository


class FertilizerService:
    # ------------------------------------------------------------------
    # Public read operations (used by Farmer view and Admin)
    # ------------------------------------------------------------------

    @staticmethod
    def get_all_active() -> List[Fertilizer]:
        session = get_session()
        try:
            return FertilizerRepository(session).get_active()
        finally:
            session.close()

    @staticmethod
    def search(keyword: str, category: Optional[str] = None) -> List[Fertilizer]:
        session = get_session()
        try:
            return FertilizerRepository(session).search(keyword, category)
        finally:
            session.close()

    @staticmethod
    def get_categories() -> List[str]:
        session = get_session()
        try:
            return FertilizerRepository(session).get_categories()
        finally:
            session.close()

    @staticmethod
    def get_by_id(fertilizer_id: int) -> Optional[Fertilizer]:
        session = get_session()
        try:
            f = FertilizerRepository(session).get(fertilizer_id)
            if f:
                # Detach from session so it can be used after close
                session.expunge(f)
            return f
        finally:
            session.close()

    @staticmethod
    def get_all() -> List[Fertilizer]:
        """Return all fertilizers including inactive (admin view)."""
        session = get_session()
        try:
            return FertilizerRepository(session).get_all()
        finally:
            session.close()

    # ------------------------------------------------------------------
    # Write operations (Admin only)
    # ------------------------------------------------------------------

    @staticmethod
    def create(
        name: str,
        category: str,
        npk_ratio: str,
        description: str,
        usage: str,
        recommended_crops: str,
        unit_price: float,
        status: bool = True,
    ) -> Fertilizer:
        session = get_session()
        try:
            repo = FertilizerRepository(session)
            f = Fertilizer(
                name=name.strip(),
                category=category.strip(),
                npk_ratio=npk_ratio.strip(),
                description=description.strip(),
                usage=usage.strip(),
                recommended_crops=recommended_crops.strip(),
                unit_price=unit_price,
                status=status,
            )
            repo.add(f)
            session.commit()
            session.refresh(f)
            return f
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def update(
        fertilizer_id: int,
        name: str,
        category: str,
        npk_ratio: str,
        description: str,
        usage: str,
        recommended_crops: str,
        unit_price: float,
        status: bool,
    ) -> bool:
        session = get_session()
        try:
            repo = FertilizerRepository(session)
            f = repo.get(fertilizer_id)
            if not f:
                return False
            f.name = name.strip()
            f.category = category.strip()
            f.npk_ratio = npk_ratio.strip()
            f.description = description.strip()
            f.usage = usage.strip()
            f.recommended_crops = recommended_crops.strip()
            f.unit_price = unit_price
            f.status = status
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def delete(fertilizer_id: int) -> bool:
        session = get_session()
        try:
            repo = FertilizerRepository(session)
            f = repo.get(fertilizer_id)
            if not f:
                return False
            repo.delete(f)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
