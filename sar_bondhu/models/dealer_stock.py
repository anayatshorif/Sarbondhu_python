"""DealerStock model — junction between Dealer and Fertilizer with quantity."""
from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sar_bondhu.database.connection import Base


class DealerStock(Base):
    __tablename__ = "dealer_stock"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dealer_id = Column(Integer, ForeignKey("dealers.id", ondelete="CASCADE"),
                       nullable=False)
    fertilizer_id = Column(Integer,
                            ForeignKey("fertilizers.id", ondelete="CASCADE"),
                            nullable=False)
    stock_quantity = Column(Float, nullable=False, default=0.0)
    selling_price = Column(Float, nullable=False, default=0.0)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    # Relationships
    dealer = relationship("Dealer", back_populates="stocks")
    fertilizer = relationship("Fertilizer", back_populates="dealer_stocks")

    def __repr__(self) -> str:
        return (
            f"<DealerStock dealer={self.dealer_id} "
            f"fertilizer={self.fertilizer_id} qty={self.stock_quantity}>"
        )
