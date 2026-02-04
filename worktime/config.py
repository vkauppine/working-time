"""Configuration management for WorkTime CLI."""

from pathlib import Path


class Config:
    """Configuration settings for WorkTime."""

    @staticmethod
    def get_data_dir() -> Path:
        """Get the data directory path."""
        data_dir = Path.home() / ".worktime"
        data_dir.mkdir(exist_ok=True)
        return data_dir

    @staticmethod
    def get_data_file() -> Path:
        """Get the data file path."""
        return Config.get_data_dir() / "data.json"
