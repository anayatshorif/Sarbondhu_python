"""General purpose utility helpers."""
from datetime import datetime


def format_date(dt: datetime) -> str:
    """Format a datetime for display."""
    if not dt:
        return ""
    return dt.strftime("%d %b %Y, %I:%M %p")


def format_date_short(dt: datetime) -> str:
    if not dt:
        return ""
    return dt.strftime("%d/%m/%Y")


def format_currency(amount: float) -> str:
    """Format amount as Bangladeshi Taka."""
    return f"৳ {amount:,.2f}"


def crops_list(crops_str: str) -> list:
    """Split comma-separated crops string into a clean list."""
    if not crops_str:
        return []
    return [c.strip() for c in crops_str.split(",") if c.strip()]
