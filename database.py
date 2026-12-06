"""
TG COLLECTOR - Database Management
SQLite database for export history, settings, and local data.
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from config import Config


class Database:
    """Manages local SQLite database for the application."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self._init_database()

    @contextmanager
    def _connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_database(self):
        """Initialize database tables."""
        with self._connection() as conn:
            cursor = conn.cursor()

            # Export history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS export_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    export_date TEXT NOT NULL,
                    group_name TEXT,
                    group_link TEXT,
                    record_count INTEGER DEFAULT 0,
                    export_format TEXT NOT NULL,
                    file_path TEXT,
                    status TEXT DEFAULT 'completed',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Application settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Account info table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS account_info (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    user_id INTEGER,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    phone TEXT,
                    connected_at TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_export_date
                ON export_history(export_date DESC)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_export_group
                ON export_history(group_name)
            """)

            conn.commit()

    # --- Settings Management ---
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row:
                try:
                    return json.loads(row["value"])
                except json.JSONDecodeError:
                    return row["value"]
            return default

    def set_setting(self, key: str, value: Any):
        """Set a setting value."""
        with self._connection() as conn:
            cursor = conn.cursor()
            json_value = json.dumps(value) if not isinstance(value, str) else value
            cursor.execute("""
                INSERT INTO settings (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
            """, (key, json_value, datetime.now().isoformat()))
            conn.commit()

    # --- Account Info Management ---
    def save_account_info(self, user_data: Dict[str, Any]):
        """Save connected account information."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO account_info (id, user_id, username, first_name, last_name, phone, connected_at)
                VALUES (1, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    user_id = excluded.user_id,
                    username = excluded.username,
                    first_name = excluded.first_name,
                    last_name = excluded.last_name,
                    phone = excluded.phone,
                    connected_at = excluded.connected_at,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                user_data.get("user_id"),
                user_data.get("username"),
                user_data.get("first_name"),
                user_data.get("last_name"),
                user_data.get("phone"),
                user_data.get("connected_at", datetime.now().isoformat())
            ))
            conn.commit()

    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """Get connected account information."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM account_info WHERE id = 1")
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def clear_account_info(self):
        """Clear account information (disconnect)."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM account_info WHERE id = 1")
            conn.commit()

    # --- Export History Management ---
    def add_export_record(self, record: Dict[str, Any]) -> int:
        """Add an export record to history."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO export_history (
                    export_date, group_name, group_link, record_count,
                    export_format, file_path, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record.get("export_date", datetime.now().isoformat()),
                record.get("group_name"),
                record.get("group_link"),
                record.get("record_count", 0),
                record.get("export_format", "txt"),
                record.get("file_path"),
                record.get("status", "completed")
            ))
            conn.commit()
            return cursor.lastrowid

    def get_export_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get export history records."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM export_history
                ORDER BY export_date DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def get_export_by_id(self, export_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific export record."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM export_history WHERE id = ?", (export_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def delete_export_record(self, export_id: int) -> bool:
        """Delete an export record."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM export_history WHERE id = ?", (export_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_export_history(self) -> int:
        """Clear all export history."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM export_history")
            conn.commit()
            return cursor.rowcount

    def get_export_stats(self) -> Dict[str, Any]:
        """Get export statistics."""
        with self._connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total FROM export_history")
            total = cursor.fetchone()["total"]
            cursor.execute("SELECT SUM(record_count) as total_records FROM export_history")
            total_records = cursor.fetchone()["total_records"] or 0
            cursor.execute("""
                SELECT export_format, COUNT(*) as count
                FROM export_history
                GROUP BY export_format
            """)
            formats = {row["export_format"]: row["count"] for row in cursor.fetchall()}
            return {
                "total_exports": total,
                "total_records": total_records,
                "by_format": formats
            }


# Global database instance
db = Database()