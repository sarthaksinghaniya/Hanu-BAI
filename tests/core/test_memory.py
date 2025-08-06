"""
Unit tests for the memory module.
"""
import pytest
import json
import time
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from core.memory import Memory

class TestMemory:
    """Test cases for the Memory class."""
    
    def test_init_creates_tables(self, temp_db):
        """Test that initialization creates required tables."""
        # Test with a fresh database
        mem = Memory(db_path=temp_db)
        
        # Verify tables were created
        cursor = mem.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            AND name IN ('preferences', 'history', 'behavior_logs')
        """)
        tables = {row[0] for row in cursor.fetchall()}
        assert tables == {'preferences', 'history', 'behavior_logs'}
        
        mem.close()
    
    def test_set_get_preference(self, temp_db):
        """Test setting and getting preferences."""
        mem = Memory(db_path=temp_db)
        
        # Test setting a preference
        mem.set_preference('theme', 'dark')
        
        # Test getting it back
        assert mem.get_preference('theme') == 'dark'
        
        # Test default value
        assert mem.get_preference('nonexistent', 'default') == 'default'
        
        mem.close()
    
    def test_log_command_history(self, temp_db):
        """Test command history logging."""
        mem = Memory(db_path=temp_db)
        
        # Log a command
        timestamp = int(time.time())
        mem.log_command('test_command', {'arg1': 'value1'}, success=True, timestamp=timestamp)
        
        # Retrieve history
        history = mem.get_command_history(limit=1)
        
        # Verify the logged command
        assert len(history) == 1
        assert history[0]['command'] == 'test_command'
        assert history[0]['args'] == '{"arg1": "value1"}'
        assert history[0]['success'] == 1
        assert history[0]['timestamp'] == timestamp
        
        mem.close()
    
    def test_behavior_logging(self, temp_db):
        """Test behavior logging and retrieval."""
        mem = Memory(db_path=temp_db)
        
        # Log some behavior
        mem.log_behavior('test_event', {'key': 'value'})
        
        # Retrieve logs
        logs = mem.get_behavior_logs(limit=1)
        
        # Verify the log entry
        assert len(logs) == 1
        assert logs[0]['event_type'] == 'test_event'
        assert logs[0]['data'] == '{"key": "value"}'
        
        mem.close()
    
    def test_cleanup_old_logs(self, temp_db):
        """Test cleanup of old log entries."""
        mem = Memory(db_path=temp_db)
        
        # Add some old logs
        old_timestamp = int((datetime.now() - timedelta(days=31)).timestamp())
        mem.log_command('old_command', {}, timestamp=old_timestamp)
        
        # Add a recent log
        recent_timestamp = int(time.time())
        mem.log_command('recent_command', {}, timestamp=recent_timestamp)
        
        # Clean up logs older than 30 days
        mem.cleanup_old_logs(days=30)
        
        # Verify only recent log remains
        history = mem.get_command_history()
        assert len(history) == 1
        assert history[0]['command'] == 'recent_command'
        
        mem.close()
    
    def test_context_manager(self, temp_db):
        """Test the context manager interface."""
        with Memory(db_path=temp_db) as mem:
            mem.set_preference('test', 'value')
            assert mem.get_preference('test') == 'value'
        
        # Connection should be closed after context manager exits
        with pytest.raises(sqlite3.ProgrammingError):
            mem.get_preference('test')
