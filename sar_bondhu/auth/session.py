"""
Simple in-memory session manager — holds the currently logged-in user.
"""
from typing import Optional


class Session:
    """Singleton-style in-process session."""

    _user_type: Optional[str] = None   # 'admin' | 'dealer' | None
    _user_id: Optional[int] = None
    _user_name: Optional[str] = None
    _user_obj = None

    @classmethod
    def login(cls, user_type: str, user_obj) -> None:
        cls._user_type = user_type
        cls._user_id = user_obj.id
        cls._user_name = user_obj.name
        cls._user_obj = user_obj

    @classmethod
    def logout(cls) -> None:
        cls._user_type = None
        cls._user_id = None
        cls._user_name = None
        cls._user_obj = None

    @classmethod
    def is_logged_in(cls) -> bool:
        return cls._user_id is not None

    @classmethod
    def is_admin(cls) -> bool:
        return cls._user_type == "admin"

    @classmethod
    def is_dealer(cls) -> bool:
        return cls._user_type == "dealer"

    @classmethod
    def user_id(cls) -> Optional[int]:
        return cls._user_id

    @classmethod
    def user_name(cls) -> Optional[str]:
        return cls._user_name

    @classmethod
    def user_obj(cls):
        return cls._user_obj
