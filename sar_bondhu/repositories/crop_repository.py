"""CropRecommendation data access."""
from typing import List
from sqlalchemy.orm import Session
from sar_bondhu.models.crop_recommendation import CropRecommendation
from sar_bondhu.repositories.base_repository import BaseRepository


class CropRepository(BaseRepository[CropRecommendation]):
    def __init__(self, session: Session):
        super().__init__(session, CropRecommendation)

    def get_by_crop(self, crop_name: str) -> List[CropRecommendation]:
        return (
            self._session.query(CropRecommendation)
            .filter(CropRecommendation.crop_name.ilike(crop_name))
            .all()
        )

    def get_all_crops(self) -> List[str]:
        rows = (
            self._session.query(CropRecommendation.crop_name)
            .distinct()
            .order_by(CropRecommendation.crop_name)
            .all()
        )
        return [r[0] for r in rows]

    def get_by_fertilizer(self, fertilizer_id: int) -> List[CropRecommendation]:
        return (
            self._session.query(CropRecommendation)
            .filter(CropRecommendation.fertilizer_id == fertilizer_id)
            .all()
        )

    def delete_by_fertilizer(self, fertilizer_id: int) -> None:
        self._session.query(CropRecommendation).filter(
            CropRecommendation.fertilizer_id == fertilizer_id
        ).delete()
