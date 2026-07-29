"""Dealer model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from sar_bondhu.database.connection import Base


class Dealer(Base):
    __tablename__ = "dealers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)   # bcrypt hash
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    shop_name = Column(String(150), nullable=True)
    district = Column(String(100), nullable=True)
    upazila = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    status = Column(Boolean, default=True, nullable=False)   # True = active
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    stocks = relationship("DealerStock", back_populates="dealer",
                          cascade="all, delete-orphan")
    sales = relationship("Sale", back_populates="dealer",
                         cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Dealer id={self.id} username={self.username!r}>"
