"""ActivityLog model — audit trail for admin and dealer actions."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from sar_bondhu.database.connection import Base


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_type = Column(String(20), nullable=False)   # 'admin' | 'dealer'
    user_id = Column(Integer, nullable=False)
    activity = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return (
            f"<ActivityLog user_type={self.user_type!r} "
            f"user_id={self.user_id} activity={self.activity[:30]!r}>"
        )
