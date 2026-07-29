"""Business logic for dealer management (Admin only)."""
from typing import List, Optional
from sar_bondhu.database.connection import get_session
from sar_bondhu.models.dealer import Dealer
from sar_bondhu.repositories.dealer_repository import DealerRepository
from sar_bondhu.services.auth_service import hash_password


class DealerService:

    @staticmethod
    def get_all() -> List[Dealer]:
        session = get_session()
        try:
            return DealerRepository(session).get_all()
        finally:
            session.close()

    @staticmethod
    def get_active() -> List[Dealer]:
        session = get_session()
        try:
            return DealerRepository(session).get_active()
        finally:
            session.close()

    @staticmethod
    def get_by_id(dealer_id: int) -> Optional[Dealer]:
        session = get_session()
        try:
            d = DealerRepository(session).get(dealer_id)
            if d:
                session.expunge(d)
            return d
        finally:
            session.close()

    @staticmethod
    def create(
        name: str,
        username: str,
        password: str,
        phone: str,
        email: str,
        shop_name: str,
        district: str,
        upazila: str,
        address: str,
    ) -> Dealer:
        session = get_session()
        try:
            repo = DealerRepository(session)
            dealer = Dealer(
                name=name.strip(),
                username=username.strip(),
                password=hash_password(password),
                phone=phone.strip(),
                email=email.strip(),
                shop_name=shop_name.strip(),
                district=district.strip(),
                upazila=upazila.strip(),
                address=address.strip(),
                status=True,
            )
            repo.add(dealer)
            session.commit()
            session.refresh(dealer)
            return dealer
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def update(
        dealer_id: int,
        name: str,
        phone: str,
        email: str,
        shop_name: str,
        district: str,
        upazila: str,
        address: str,
    ) -> bool:
        session = get_session()
        try:
            repo = DealerRepository(session)
            d = repo.get(dealer_id)
            if not d:
                return False
            d.name = name.strip()
            d.phone = phone.strip()
            d.email = email.strip()
            d.shop_name = shop_name.strip()
            d.district = district.strip()
            d.upazila = upazila.strip()
            d.address = address.strip()
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def reset_password(dealer_id: int, new_password: str) -> bool:
        session = get_session()
        try:
            repo = DealerRepository(session)
            d = repo.get(dealer_id)
            if not d:
                return False
            d.password = hash_password(new_password)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def set_status(dealer_id: int, active: bool) -> bool:
        session = get_session()
        try:
            repo = DealerRepository(session)
            d = repo.get(dealer_id)
            if not d:
                return False
            d.status = active
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def delete(dealer_id: int) -> bool:
        session = get_session()
        try:
            repo = DealerRepository(session)
            d = repo.get(dealer_id)
            if not d:
                return False
            repo.delete(d)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @staticmethod
    def change_own_password(dealer_id: int, old_password: str, new_password: str) -> bool:
        """Allow a dealer to change their own password after verifying the old one."""
        from sar_bondhu.services.auth_service import verify_password
        session = get_session()
        try:
            repo = DealerRepository(session)
            d = repo.get(dealer_id)
            if not d:
                return False
            if not verify_password(old_password, d.password):
                return False
            d.password = hash_password(new_password)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
