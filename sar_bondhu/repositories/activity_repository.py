"""ActivityLog data access."""
from typing import List
from sqlalchemy.orm import Session
from sar_bondhu.models.activity_log import ActivityLog
from sar_bondhu.repositories.base_repository import BaseRepository


class ActivityRepository(BaseRepository[ActivityLog]):
    def __init__(self, session: Session):
        super().__init__(session, ActivityLog)

    def get_recent(self, limit: int = 20) -> List[ActivityLog]:
        return (
            self._session.query(ActivityLog)
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
            .all()
        )

    def log(self, user_type: str, user_id: int, activity: str) -> None:
        entry = ActivityLog(
            user_type=user_type,
            user_id=user_id,
            activity=activity,
        )
        self._session.add(entry)
        self._session.flush()
