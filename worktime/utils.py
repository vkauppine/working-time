"""Utility functions for WorkTime CLI."""

from datetime import datetime, timedelta
from typing import Tuple


def parse_time_input(time_str: str, date: datetime = None) -> datetime:
    """
    Parse time string in hh:mm format.

    Args:
        time_str: Time string in format "hh:mm" (e.g., "09:30")
        date: Date to apply time to (defaults to today)

    Returns:
        datetime object with the parsed time

    Raises:
        ValueError: If time format is invalid
    """
    if date is None:
        date = datetime.now()

    try:
        time_parts = time_str.strip().split(":")
        if len(time_parts) != 2:
            raise ValueError("Time must be in hh:mm format")

        hour = int(time_parts[0])
        minute = int(time_parts[1])

        if not (0 <= hour <= 23):
            raise ValueError("Hour must be between 0 and 23")
        if not (0 <= minute <= 59):
            raise ValueError("Minute must be between 0 and 59")

        return date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    except (ValueError, IndexError) as e:
        raise ValueError(f"Invalid time format '{time_str}'. Use hh:mm format (e.g., 09:30)") from e


def format_duration(minutes: int) -> str:
    """
    Format duration in minutes to human-readable string.

    Args:
        minutes: Duration in minutes

    Returns:
        Formatted string like "8h 30m" or "45m"
    """
    if minutes < 0:
        return "0m"

    hours = minutes // 60
    mins = minutes % 60

    if hours > 0 and mins > 0:
        return f"{hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h"
    else:
        return f"{mins}m"


def get_week_bounds(date: datetime = None) -> Tuple[datetime, datetime]:
    """
    Get the start and end of the week for a given date.

    Args:
        date: Date to get week bounds for (defaults to today)

    Returns:
        Tuple of (week_start, week_end) as datetime objects
    """
    if date is None:
        date = datetime.now()

    # Start of week (Monday)
    week_start = date - timedelta(days=date.weekday())
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    # End of week (Sunday)
    week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)

    return week_start, week_end


def get_month_bounds(year: int = None, month: int = None) -> Tuple[datetime, datetime]:
    """
    Get the start and end of a month.

    Args:
        year: Year (defaults to current year)
        month: Month (defaults to current month)

    Returns:
        Tuple of (month_start, month_end) as datetime objects
    """
    if year is None or month is None:
        now = datetime.now()
        year = year or now.year
        month = month or now.month

    # Start of month
    month_start = datetime(year, month, 1, 0, 0, 0)

    # End of month (first day of next month - 1 second)
    if month == 12:
        month_end = datetime(year + 1, 1, 1, 0, 0, 0) - timedelta(seconds=1)
    else:
        month_end = datetime(year, month + 1, 1, 0, 0, 0) - timedelta(seconds=1)

    return month_start, month_end


def format_datetime(dt: datetime, include_date: bool = True, include_time: bool = True) -> str:
    """
    Format datetime for display.

    Args:
        dt: Datetime to format
        include_date: Include date in output
        include_time: Include time in output

    Returns:
        Formatted string
    """
    if include_date and include_time:
        return dt.strftime("%Y-%m-%d %H:%M")
    elif include_date:
        return dt.strftime("%Y-%m-%d")
    elif include_time:
        return dt.strftime("%H:%M")
    return ""
