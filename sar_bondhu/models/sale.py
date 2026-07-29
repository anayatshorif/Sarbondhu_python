"""Sale model — records every completed sale transaction."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sar_bondhu.database.connection import Base


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_no = Column(String(50), unique=True, nullable=False)
    dealer_id = Column(Integer, ForeignKey("dealers.id", ondelete="CASCADE"),
                       nullable=False)
    fertilizer_id = Column(Integer,
                            ForeignKey("fertilizers.id", ondelete="SET NULL"),
                            nullable=True)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    customer_name = Column(String(150), nullable=True)
    customer_phone = Column(String(20), nullable=True)
    sale_date = Column(DateTime, default=datetime.utcnow)

    # Relationships
    dealer = relationship("Dealer", back_populates="sales")
    fertilizer = relationship("Fertilizer", back_populates="sales")

    def __repr__(self) -> str:
        return f"<Sale invoice={self.invoice_no!r} total={self.total_price}>"
