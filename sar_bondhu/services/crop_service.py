"""Crop recommendation business logic."""
from typing import List
from sar_bondhu.database.connection import get_session
from sar_bondhu.models.crop_recommendation import CropRecommendation
from sar_bondhu.repositories.crop_repository import CropRepository


class CropService:

    @staticmethod
    def get_all_crops() -> List[str]:
        session = get_session()
        try:
            return CropRepository(session).get_all_crops()
        finally:
            session.close()

    @staticmethod
    def get_fertilizers_for_crop(crop_name: str) -> List[CropRecommendation]:
        session = get_session()
        try:
            return CropRepository(session).get_by_crop(crop_name)
        finally:
            session.close()

    @staticmethod
    def add_recommendation(crop_name: str, fertilizer_id: int) -> CropRecommendation:
        session = get_session()
        try:
            repo = CropRepository(session)
            rec = CropRecommendation(
                crop_name=crop_name.strip().title(),
                fertilizer_id=fertilizer_id,
            )
            repo.add(rec)
            session.commit()
            session.refresh(rec)
            return rec
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def delete_recommendation(rec_id: int) -> bool:
        session = get_session()
        try:
            repo = CropRepository(session)
            rec = repo.get(rec_id)
            if not rec:
                return False
            repo.delete(rec)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def delete_all_for_fertilizer(fertilizer_id: int) -> None:
        session = get_session()
        try:
            CropRepository(session).delete_by_fertilizer(fertilizer_id)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
