"""Time utilities for call generation."""

from datetime import datetime, timezone
from typing import Optional


def parse_iso_or_now(iso_str: Optional[str] = None) -> datetime:
    """Parse ISO string or return current UTC time."""
    if iso_str:
        # Handle both with and without timezone
        dt = datetime.fromisoformat(iso_str.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    return datetime.now(timezone.utc)


def to_iso(dt: datetime) -> str:
    """Convert datetime to HH:MM:SS format."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.strftime("%H:%M:%S")


def get_date_key(dt: datetime, rotation: str) -> str:
    """Get the file rotation key for a datetime.
    
    Args:
        dt: Datetime to get key for
        rotation: One of "None", "Day", "Week", "Month"
    
    Returns:
        Key string for file naming
    """
    if rotation == "Day":
        return dt.strftime("%Y-%m-%d")
    elif rotation == "Week":
        # ISO week format: YYYY-Www
        year, week, _ = dt.isocalendar()
        return f"{year}-W{week:02d}"
    elif rotation == "Month":
        return dt.strftime("%Y-%m")
    else:  # "None"
        return ""


def get_call_number(dt: datetime, sequence: int) -> str:
    """Generate call number in format YYYYDDMM-####.
    
    Args:
        dt: Datetime for the call
        sequence: Sequence number (1-9999)
    
    Returns:
        Call number string
    """
    year = dt.year
    day = dt.day
    month = dt.month
    return f"{year}{day:02d}{month:02d}-{sequence:04d}"

