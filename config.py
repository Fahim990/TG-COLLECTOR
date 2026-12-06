"""
TG COLLECTOR - Configuration Management
Centralized configuration with environment variable support.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration with defaults and environment overrides."""

    # Application metadata
    APP_NAME = "TG COLLECTOR"
    APP_VERSION = "1.0.0"
    APP_TAGLINE = "ADVANCED TELEGRAM TERMINAL EDITION"

    # Telegram API
    API_ID = os.getenv("API_ID")
    API_HASH = os.getenv("API_HASH")
    SESSION_NAME = os.getenv("SESSION_NAME", "tg_collector_session")

    # Paths
    BASE_DIR = Path(__file__).parent
    EXPORT_DIR = BASE_DIR / os.getenv("EXPORT_DIR", "exports")
    ASSETS_DIR = BASE_DIR / "assets"
    DATABASE_PATH = BASE_DIR / "tg_collector.db"
    SESSION_PATH = BASE_DIR / f"{SESSION_NAME}.session"

    # UI Theme
    THEME = os.getenv("THEME", "dark")

    # Color schemes
    THEMES = {
        "dark": {
            "background": "#0a0a0f",
            "surface": "#11111a",
            "primary": "#00d4ff",
            "secondary": "#7c3aed",
            "accent": "#00ff88",
            "warning": "#ffaa00",
            "error": "#ff3366",
            "text": "#e8e8f0",
            "text_dim": "#6b6b80",
            "border": "#2a2a3e",
            "success": "#00ff88",
        },
        "navy": {
            "background": "#050d1a",
            "surface": "#0a1628",
            "primary": "#00aaff",
            "secondary": "#6366f1",
            "accent": "#00e676",
            "warning": "#ffb300",
            "error": "#ff4444",
            "text": "#d0d8e8",
            "text_dim": "#5a6a8a",
            "border": "#1a2a4a",
            "success": "#00e676",
        },
        "cyberpunk": {
            "background": "#0d0d0d",
            "surface": "#1a0a2e",
            "primary": "#ff00ff",
            "secondary": "#00ffff",
            "accent": "#ffff00",
            "warning": "#ff8800",
            "error": "#ff0044",
            "text": "#ffffff",
            "text_dim": "#8888aa",
            "border": "#ff00ff",
            "success": "#00ff88",
        }
    }

    @classmethod
    def get_colors(cls) -> dict:
        """Get current theme colors."""
        return cls.THEMES.get(cls.THEME, cls.THEMES["dark"])

    @classmethod
    def validate(cls) -> tuple[bool, list[str]]:
        """Validate required configuration."""
        errors = []
        if not cls.API_ID:
            errors.append("API_ID not set. Please configure in .env file.")
        if not cls.API_HASH:
            errors.append("API_HASH not set. Please configure in .env file.")
        if cls.API_ID and not cls.API_ID.isdigit():
            errors.append("API_ID must be a numeric value.")
        return len(errors) == 0, errors


# Ensure export directory exists
Config.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
Config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)