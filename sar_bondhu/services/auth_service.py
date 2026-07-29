"""
Authentication service.
Handles login verification and password hashing with bcrypt.
"""
from typing import Optional, Tuple
import bcrypt
from sar_bondhu.database.connection import get_session
from sar_bondhu.repositories.admin_repository import AdminRepository
from sar_bondhu.repositories.dealer_repository import DealerRepository


def hash_password(plain: str) -> str:
    """Return a bcrypt hash of *plain*."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches the *hashed* bcrypt digest."""
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except Exception:
        return False


def login_admin(username: str, password: str) -> Tuple[bool, Optional[object]]:
    """
    Validate admin credentials.
    Returns (True, admin_obj) on success, (False, None) on failure.
    """
    session = get_session()
    try:
        repo = AdminRepository(session)
        admin = repo.get_by_username(username.strip())
        if admin and verify_password(password, admin.password):
            return True, admin
        return False, None
    finally:
        session.close()


def login_dealer(username: str, password: str) -> Tuple[bool, Optional[object]]:
    """
    Validate dealer credentials and check account is active.
    Returns (True, dealer_obj) on success, (False, None) on failure.
    """
    session = get_session()
    try:
        repo = DealerRepository(session)
        dealer = repo.get_by_username(username.strip())
        if dealer and dealer.status and verify_password(password, dealer.password):
            return True, dealer
        return False, None
    finally:
        session.close()
