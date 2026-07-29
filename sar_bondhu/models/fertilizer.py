"""Fertilizer model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from sar_bondhu.database.connection import Base


class Fertilizer(Base):
    __tablename__ = "fertilizers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), unique=True, nullable=False)
    category = Column(String(100), nullable=False)
    npk_ratio = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    usage = Column(Text, nullable=True)
    recommended_crops = Column(Text, nullable=True)   # comma-separated
    unit_price = Column(Float, nullable=False, default=0.0)
    status = Column(Boolean, default=True, nullable=False)   # True = active
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    dealer_stocks = relationship("DealerStock", back_populates="fertilizer",
                                 cascade="all, delete-orphan")
    sales = relationship("Sale", back_populates="fertilizer")
    crop_recs = relationship("CropRecommendation", back_populates="fertilizer",
                              cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Fertilizer id={self.id} name={self.name!r}>"
