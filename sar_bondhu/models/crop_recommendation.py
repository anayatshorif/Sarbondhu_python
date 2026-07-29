"""CropRecommendation model — links crops to fertilizers."""
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from sar_bondhu.database.connection import Base


class CropRecommendation(Base):
    __tablename__ = "crop_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_name = Column(String(100), nullable=False)
    fertilizer_id = Column(Integer,
                            ForeignKey("fertilizers.id", ondelete="CASCADE"),
                            nullable=False)

    fertilizer = relationship("Fertilizer", back_populates="crop_recs")

    def __repr__(self) -> str:
        return f"<CropRec crop={self.crop_name!r} fertilizer={self.fertilizer_id}>"
