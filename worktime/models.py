"""Data models for WorkTime CLI."""

import uuid
from datetime import datetime
from typing import Optional


class Session:
    """Represents a work session."""

    def __init__(
        self,
        id: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        duration_minutes: Optional[int] = None,
        status: str = "active",
    ):
        self.id = id
        self.start_time = start_time
        self.end_time = end_time
        self.duration_minutes = duration_minutes
        self.status = status

    @classmethod
    def create(cls, start_time: Optional[datetime] = None) -> "Session":
        """Create a new session."""
        if start_time is None:
            start_time = datetime.now()
        return cls(
            id=str(uuid.uuid4()),
            start_time=start_time,
            status="active",
        )

    def complete(self, end_time: Optional[datetime] = None) -> None:
        """Complete the session."""
        if end_time is None:
            end_time = datetime.now()
        self.end_time = end_time
        self.status = "completed"
        if self.start_time and self.end_time:
            duration = self.end_time - self.start_time
            self.duration_minutes = int(duration.total_seconds() / 60)

    def to_dict(self) -> dict:
        """Convert session to dictionary."""
        return {
            "id": self.id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_minutes": self.duration_minutes,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """Create session from dictionary."""
        return cls(
            id=data["id"],
            start_time=datetime.fromisoformat(data["start_time"]) if data.get("start_time") else None,
            end_time=datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            duration_minutes=data.get("duration_minutes"),
            status=data.get("status", "active"),
        )
