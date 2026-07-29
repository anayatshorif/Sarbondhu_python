"""Admin-specific data access."""
from sqlalchemy.orm import Session
from sar_bondhu.models.admin import Admin
from sar_bondhu.repositories.base_repository import BaseRepository


class AdminRepository(BaseRepository[Admin]):
    def __init__(self, session: Session):
        super().__init__(session, Admin)

    def get_by_username(self, username: str):
        return (
            self._session.query(Admin)
            .filter(Admin.username == username)
            .first()
        )
