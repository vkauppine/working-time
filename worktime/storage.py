"""Data storage and persistence for WorkTime CLI."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .config import Config
from .models import Session


class DataStore:
    """Handles JSON persistence for work sessions."""

    def __init__(self, data_file: Optional[Path] = None):
        """Initialize the data store."""
        self.data_file = data_file or Config.get_data_file()
        self._ensure_data_file()

    def _ensure_data_file(self) -> None:
        """Ensure the data file exists."""
        if not self.data_file.exists():
            self._write_data({"sessions": []})

    def _read_data(self) -> dict:
        """Read data from JSON file."""
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"sessions": []}

    def _write_data(self, data: dict) -> None:
        """Write data to JSON file."""
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_sessions(self) -> List[Session]:
        """Load all sessions from storage."""
        data = self._read_data()
        sessions = []
        for session_data in data.get("sessions", []):
            try:
                sessions.append(Session.from_dict(session_data))
            except (KeyError, ValueError):
                continue
        return sessions

    def save_session(self, session: Session) -> None:
        """Save a session to storage."""
        data = self._read_data()
        sessions = data.get("sessions", [])

        # Update existing session or add new one
        session_dict = session.to_dict()
        found = False
        for i, existing in enumerate(sessions):
            if existing.get("id") == session.id:
                sessions[i] = session_dict
                found = True
                break

        if not found:
            sessions.append(session_dict)

        data["sessions"] = sessions
        self._write_data(data)

    def get_active_session(self) -> Optional[Session]:
        """Get the currently active session."""
        sessions = self.load_sessions()
        for session in sessions:
            if session.status == "active":
                return session
        return None

    def get_sessions_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> List[Session]:
        """
        Get sessions within a date range.

        Args:
            start_date: Start of date range
            end_date: End of date range

        Returns:
            List of sessions within the date range
        """
        sessions = self.load_sessions()
        filtered_sessions = []

        for session in sessions:
            if session.start_time:
                if start_date <= session.start_time <= end_date:
                    filtered_sessions.append(session)

        # Sort by start time
        filtered_sessions.sort(key=lambda s: s.start_time)
        return filtered_sessions

    def get_sessions_by_date(self, date: datetime) -> List[Session]:
        """
        Get sessions for a specific date.

        Args:
            date: Date to get sessions for

        Returns:
            List of sessions for the date
        """
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        return self.get_sessions_by_date_range(start_of_day, end_of_day)

    def get_session_by_id(self, session_id: str) -> Optional[Session]:
        """
        Get a session by its ID.

        Args:
            session_id: Session ID to find

        Returns:
            Session if found, None otherwise
        """
        sessions = self.load_sessions()
        for session in sessions:
            if session.id == session_id:
                return session
        return None

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session by its ID.

        Args:
            session_id: Session ID to delete

        Returns:
            True if deleted, False if not found
        """
        data = self._read_data()
        sessions = data.get("sessions", [])

        # Find and remove the session
        original_length = len(sessions)
        sessions = [s for s in sessions if s.get("id") != session_id]

        if len(sessions) < original_length:
            data["sessions"] = sessions
            self._write_data(data)
            return True
        return False
