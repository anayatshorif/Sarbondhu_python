"""Input validation helpers."""
import re


def is_empty(value: str) -> bool:
    return not value or not value.strip()


def is_valid_phone(phone: str) -> bool:
    """Bangladeshi phone: 01[3-9]XXXXXXXX"""
    pattern = r"^01[3-9]\d{8}$"
    return bool(re.match(pattern, phone.strip())) if phone else True


def is_valid_email(email: str) -> bool:
    if not email or not email.strip():
        return True   # email is optional
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email.strip()))


def is_positive_number(value) -> bool:
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False


def is_non_negative(value) -> bool:
    try:
        return float(value) >= 0
    except (TypeError, ValueError):
        return False
