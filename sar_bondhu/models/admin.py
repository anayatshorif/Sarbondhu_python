"""Admin model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sar_bondhu.database.connection import Base


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)   # bcrypt hash
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Admin id={self.id} username={self.username!r}>"
