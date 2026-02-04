"""Business logic for WorkTime CLI."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from .models import Session
from .storage import DataStore
from .utils import get_month_bounds, get_week_bounds


class WorkTimeTracker:
    """Main business logic for work time tracking."""

    def __init__(self, storage: Optional[DataStore] = None):
        """Initialize the tracker."""
        self.storage = storage or DataStore()

    def login(self, start_time: Optional[datetime] = None) -> Tuple[bool, str, Optional[Session]]:
        """
        Start a new work session.

        Args:
            start_time: Optional start time (defaults to now)

        Returns:
            Tuple of (success, message, session)
        """
        # Check for existing active session
        active_session = self.storage.get_active_session()
        if active_session:
            return (
                False,
                f"Already logged in since {active_session.start_time.strftime('%H:%M')}",
                active_session,
            )

        # Create new session
        session = Session.create(start_time)
        self.storage.save_session(session)

        return (True, "Logged in successfully", session)

    def logout(self, end_time: Optional[datetime] = None) -> Tuple[bool, str, Optional[Session]]:
        """
        End the current work session.

        Args:
            end_time: Optional end time (defaults to now)

        Returns:
            Tuple of (success, message, session)
        """
        # Find active session
        active_session = self.storage.get_active_session()
        if not active_session:
            return (False, "No active session found. Use 'worktime login' first.", None)

        # Complete the session
        active_session.complete(end_time)
        self.storage.save_session(active_session)

        return (True, "Logged out successfully", active_session)

    def add_manual_entry(
        self, date: datetime, start_time: datetime, end_time: datetime
    ) -> Tuple[bool, str, Optional[Session]]:
        """
        Add a manual work session entry.

        Args:
            date: Date of the session
            start_time: Start time
            end_time: End time

        Returns:
            Tuple of (success, message, session)
        """
        # Validate times
        if end_time <= start_time:
            return (False, "End time must be after start time", None)

        # Create completed session
        session = Session.create(start_time)
        session.complete(end_time)
        self.storage.save_session(session)

        return (True, "Manual entry added successfully", session)

    def get_status(self) -> Dict:
        """
        Get current status including active session and today's total.

        Returns:
            Dictionary with status information
        """
        active_session = self.storage.get_active_session()
        today_sessions = self.storage.get_sessions_by_date(datetime.now())

        # Calculate today's total
        total_minutes = 0
        for session in today_sessions:
            if session.status == "completed" and session.duration_minutes:
                total_minutes += session.duration_minutes
            elif session.status == "active" and session.start_time:
                # Include current active session in today's total
                current_duration = datetime.now() - session.start_time
                total_minutes += int(current_duration.total_seconds() / 60)

        return {
            "active_session": active_session,
            "today_sessions": today_sessions,
            "today_total_minutes": total_minutes,
        }

    def get_daily_summary(self, date: Optional[datetime] = None) -> Dict:
        """
        Get daily summary for a specific date.

        Args:
            date: Date to get summary for (defaults to today)

        Returns:
            Dictionary with daily summary
        """
        if date is None:
            date = datetime.now()

        sessions = self.storage.get_sessions_by_date(date)
        completed_sessions = [s for s in sessions if s.status == "completed"]

        total_minutes = sum(
            s.duration_minutes for s in completed_sessions if s.duration_minutes
        )

        return {
            "date": date,
            "sessions": completed_sessions,
            "total_minutes": total_minutes,
            "session_count": len(completed_sessions),
        }

    def get_weekly_summary(self, date: Optional[datetime] = None) -> Dict:
        """
        Get weekly summary.

        Args:
            date: Date within the week (defaults to today)

        Returns:
            Dictionary with weekly summary
        """
        if date is None:
            date = datetime.now()

        week_start, week_end = get_week_bounds(date)
        sessions = self.storage.get_sessions_by_date_range(week_start, week_end)
        completed_sessions = [s for s in sessions if s.status == "completed"]

        # Group by day
        daily_totals = {}
        for i in range(7):
            day = week_start + timedelta(days=i)
            day_key = day.strftime("%Y-%m-%d")
            daily_totals[day_key] = {"date": day, "minutes": 0, "sessions": 0}

        for session in completed_sessions:
            if session.start_time and session.duration_minutes:
                day_key = session.start_time.strftime("%Y-%m-%d")
                if day_key in daily_totals:
                    daily_totals[day_key]["minutes"] += session.duration_minutes
                    daily_totals[day_key]["sessions"] += 1

        total_minutes = sum(day["minutes"] for day in daily_totals.values())
        working_days = sum(1 for day in daily_totals.values() if day["minutes"] > 0)
        avg_minutes = total_minutes / working_days if working_days > 0 else 0

        return {
            "week_start": week_start,
            "week_end": week_end,
            "daily_totals": daily_totals,
            "total_minutes": total_minutes,
            "working_days": working_days,
            "avg_minutes_per_day": int(avg_minutes),
        }

    def get_monthly_summary(self, year: Optional[int] = None, month: Optional[int] = None) -> Dict:
        """
        Get monthly summary.

        Args:
            year: Year (defaults to current year)
            month: Month (defaults to current month)

        Returns:
            Dictionary with monthly summary
        """
        if year is None or month is None:
            now = datetime.now()
            year = year or now.year
            month = month or now.month

        month_start, month_end = get_month_bounds(year, month)
        sessions = self.storage.get_sessions_by_date_range(month_start, month_end)
        completed_sessions = [s for s in sessions if s.status == "completed"]

        # Group by day
        daily_totals = {}
        current_day = month_start
        while current_day <= month_end:
            day_key = current_day.strftime("%Y-%m-%d")
            daily_totals[day_key] = {"date": current_day, "minutes": 0, "sessions": 0}
            current_day += timedelta(days=1)

        for session in completed_sessions:
            if session.start_time and session.duration_minutes:
                day_key = session.start_time.strftime("%Y-%m-%d")
                if day_key in daily_totals:
                    daily_totals[day_key]["minutes"] += session.duration_minutes
                    daily_totals[day_key]["sessions"] += 1

        total_minutes = sum(day["minutes"] for day in daily_totals.values())
        working_days = sum(1 for day in daily_totals.values() if day["minutes"] > 0)
        avg_minutes = total_minutes / working_days if working_days > 0 else 0

        return {
            "year": year,
            "month": month,
            "month_start": month_start,
            "month_end": month_end,
            "daily_totals": daily_totals,
            "total_minutes": total_minutes,
            "working_days": working_days,
            "avg_minutes_per_day": int(avg_minutes),
        }

    def get_recent_sessions(self, limit: int = 10) -> List[Session]:
        """
        Get recent sessions.

        Args:
            limit: Maximum number of sessions to return

        Returns:
            List of recent sessions
        """
        sessions = self.storage.load_sessions()
        completed_sessions = [s for s in sessions if s.status == "completed"]
        completed_sessions.sort(key=lambda s: s.start_time, reverse=True)
        return completed_sessions[:limit]

    def delete_session(self, session_id: str) -> Tuple[bool, str, Optional[Session]]:
        """
        Delete a session by its ID.

        Args:
            session_id: Session ID to delete

        Returns:
            Tuple of (success, message, session)
        """
        # Get the session first to return it
        session = self.storage.get_session_by_id(session_id)
        if not session:
            return (False, f"Session not found: {session_id}", None)

        # Delete the session
        if self.storage.delete_session(session_id):
            return (True, "Session deleted successfully", session)
        else:
            return (False, "Failed to delete session", None)

    def edit_session(
        self, session_id: str, start_time: datetime, end_time: datetime
    ) -> Tuple[bool, str, Optional[Session]]:
        """
        Edit a session's start and end times.

        Args:
            session_id: Session ID to edit
            start_time: New start time
            end_time: New end time

        Returns:
            Tuple of (success, message, session)
        """
        # Validate times
        if end_time <= start_time:
            return (False, "End time must be after start time", None)

        # Get the session
        session = self.storage.get_session_by_id(session_id)
        if not session:
            return (False, f"Session not found: {session_id}", None)

        # Update the session
        session.start_time = start_time
        session.end_time = end_time
        session.complete(end_time)  # Recalculate duration

        # Save the updated session
        self.storage.save_session(session)

        return (True, "Session updated successfully", session)
