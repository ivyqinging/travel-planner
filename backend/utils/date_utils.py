"""Date and time utilities."""

from datetime import date, time, datetime, timedelta
from typing import Optional


def days_between(start: date, end: date) -> int:
    """Calculate the number of days between two dates (inclusive)."""
    return (end - start).days + 1


def format_time_range(start_time: time, end_time: time) -> str:
    """Format a time range as 'HH:MM - HH:MM'."""
    return f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"


def format_duration_minutes(minutes: float) -> str:
    """Format duration in minutes to human-readable string."""
    if minutes < 60:
        return f"{minutes:.0f} 分钟"
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    if mins == 0:
        return f"{hours} 小时"
    return f"{hours} 小时 {mins} 分钟"


def get_weekday_cn(d: date) -> str:
    """Get Chinese weekday name for a date."""
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    return weekdays[d.weekday()]


def should_take_rest(current_activity_minutes: float, rest_threshold: float = 180) -> bool:
    """Determine if a rest break should be suggested."""
    return current_activity_minutes >= rest_threshold


def suggest_rest_duration(previous_activity_minutes: float) -> int:
    """Suggest rest duration based on previous activity length."""
    if previous_activity_minutes < 60:
        return 10
    elif previous_activity_minutes < 180:
        return 20
    else:
        return 30
