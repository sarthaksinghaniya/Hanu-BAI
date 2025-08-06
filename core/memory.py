"""
HANU-BAI Memory System
Persistent storage and retrieval of user data and system state
"""
import json
import sqlite3
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class MemorySystem:
    """
    Persistent memory system for HANU-BAI.
    Handles all data persistence using SQLite with JSON serialization for complex objects.
    """
    
    def __init__(self, db_path: str = "database/user.db"):
        """
        Initialize the memory system with database connection.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_exists()
        self._init_db()
        logger.info("Memory system initialized")
    
    def _ensure_db_exists(self):
        """Ensure the database directory and file exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
    
    def _get_connection(self):
        """Create and return a new database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_db(self):
        """Initialize database tables if they don't exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Key-value store for general data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS kv_store (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # User behavior logs
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS behavior_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action_type TEXT NOT NULL,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Command history
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS command_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    response TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN DEFAULT 1
                )
            ''')
            
            # User preferences
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    user_id TEXT PRIMARY KEY,
                    preferences TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
    
    def store(self, key: str, value: Any) -> bool:
        """
        Store a key-value pair in the database.
        
        Args:
            key: The key to store the value under
            value: The value to store (will be JSON serialized)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            serialized_value = json.dumps(value, ensure_ascii=False)
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO kv_store (key, value, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                ''', (key, serialized_value))
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error storing key '{key}': {e}")
            return False
    
    def retrieve(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a value from the database by key.
        
        Args:
            key: The key to retrieve
            default: Default value to return if key not found
            
        Returns:
            The stored value or default if not found
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT value FROM kv_store WHERE key = ?', (key,))
                result = cursor.fetchone()
                if result:
                    return json.loads(result[0])
                return default
        except Exception as e:
            logger.error(f"Error retrieving key '{key}': {e}")
            return default
    
    def log_behavior(self, action_type: str, details: Dict = None) -> bool:
        """
        Log user behavior for analysis and learning.
        
        Args:
            action_type: Type of action being logged
            details: Additional details about the action
            
        Returns:
            bool: True if logged successfully
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO behavior_logs (action_type, details)
                    VALUES (?, ?)
                ''', (action_type, json.dumps(details) if details else None))
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error logging behavior: {e}")
            return False
    
    def log_command(self, command: str, response: str, success: bool = True) -> bool:
        """
        Log a command and its response.
        
        Args:
            command: The command that was executed
            response: The system's response
            success: Whether the command was successful
            
        Returns:
            bool: True if logged successfully
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO command_history (command, response, success)
                    VALUES (?, ?, ?)
                ''', (command, response, success))
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error logging command: {e}")
            return False
    
    def get_command_history(self, limit: int = 10) -> List[Dict]:
        """
        Retrieve command history.
        
        Args:
            limit: Maximum number of history items to return
            
        Returns:
            List of command history items
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, command, response, timestamp, success
                    FROM command_history
                    ORDER BY timestamp DESC
                    LIMIT ?
                ''', (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error retrieving command history: {e}")
            return []
    
    def get_behavior_patterns(self, action_type: str = None, limit: int = 100) -> List[Dict]:
        """
        Retrieve behavior patterns.
        
        Args:
            action_type: Filter by action type
            limit: Maximum number of patterns to return
            
        Returns:
            List of behavior patterns
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                if action_type:
                    cursor.execute('''
                        SELECT id, action_type, details, timestamp
                        FROM behavior_logs
                        WHERE action_type = ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (action_type, limit))
                else:
                    cursor.execute('''
                        SELECT id, action_type, details, timestamp
                        FROM behavior_logs
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (limit,))
                
                results = []
                for row in cursor.fetchall():
                    result = dict(row)
                    if result.get('details'):
                        try:
                            result['details'] = json.loads(result['details'])
                        except json.JSONDecodeError:
                            pass
                    results.append(result)
                return results
        except Exception as e:
            logger.error(f"Error retrieving behavior patterns: {e}")
            return []
