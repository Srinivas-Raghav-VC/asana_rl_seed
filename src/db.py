"""
Database initialization and connection management.
"""

import sqlite3
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database connection and initialization."""

    def __init__(self, db_path: str = "output/asana_simulation.sqlite"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self) -> sqlite3.Connection:
        """Establish database connection with optimizations."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute("PRAGMA journal_mode = WAL")
        self.connection.execute("PRAGMA synchronous = NORMAL")
        self.connection.execute("PRAGMA cache_size = -10000")  # 10MB cache
        logger.info(f"Connected to database: {self.db_path}")
        return self.connection

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    def execute_script(self, script_path: str):
        """Execute SQL script file."""
        if not self.connection:
            self.connect()

        with open(script_path, "r") as f:
            script = f.read()

        self.connection.executescript(script)
        self.connection.commit()
        logger.info(f"Executed script: {script_path}")

    def execute(self, sql: str, params: tuple = ()):
        """Execute single SQL statement."""
        if not self.connection:
            self.connect()
        cursor = self.connection.execute(sql, params)
        self.connection.commit()
        return cursor

    def executemany(self, sql: str, params_list: list):
        """Execute multiple SQL statements with parameters."""
        if not self.connection:
            self.connect()
        cursor = self.connection.executemany(sql, params_list)
        self.connection.commit()
        return cursor

    def query(self, sql: str, params: tuple = ()):
        """Execute query and return results."""
        if not self.connection:
            self.connect()
        cursor = self.connection.execute(sql, params)
        return cursor.fetchall()

    def get_last_insert_id(self) -> int:
        """Get last inserted row ID."""
        if not self.connection:
            self.connect()
        return self.connection.execute("SELECT last_insert_rowid()").fetchone()[0]

    def insert(self, table: str, data: dict) -> int:
        """Insert row and return last insert ID."""
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        self.execute(sql, tuple(data.values()))
        return self.get_last_insert_id()

    def insert_many(self, table: str, data_list: list) -> None:
        """Insert multiple rows efficiently."""
        if not data_list:
            return

        columns = ", ".join(data_list[0].keys())
        placeholders = ", ".join(["?"] * len(data_list[0]))
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        params = [tuple(row.values()) for row in data_list]
        self.executemany(sql, params)
        logger.info(f"Inserted {len(data_list)} rows into {table}")

    def get_count(self, table: str) -> int:
        """Get row count for table."""
        result = self.query(f"SELECT COUNT(*) as count FROM {table}")
        return result[0]["count"]

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
