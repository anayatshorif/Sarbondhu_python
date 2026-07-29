"""Generic base repository with common CRUD helpers."""
from typing import Type, TypeVar, Generic, Optional, List
from sqlalchemy.orm import Session
from sar_bondhu.database.connection import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Provides get/list/add/update/delete for any SQLAlchemy model."""

    def __init__(self, session: Session, model: Type[ModelType]):
        self._session = session
        self._model = model

    def get(self, record_id: int) -> Optional[ModelType]:
        return self._session.get(self._model, record_id)

    def get_all(self) -> List[ModelType]:
        return self._session.query(self._model).all()

    def add(self, obj: ModelType) -> ModelType:
        self._session.add(obj)
        self._session.flush()   # populate auto-generated id immediately
        return obj

    def delete(self, obj: ModelType) -> None:
        self._session.delete(obj)
        self._session.flush()

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
