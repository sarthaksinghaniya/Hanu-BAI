"""
Test configuration and fixtures for HANU-BAI
"""
import os
import tempfile
import pytest
import sqlite3
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add the project root to the Python path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def temp_db():
    """Create a temporary database for testing"""
    # Create a temporary file
    fd, db_path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    # Set up the database
    conn = sqlite3.connect(db_path)
    yield db_path
    
    # Clean up
    conn.close()
    try:
        os.unlink(db_path)
    except OSError:
        pass

@pytest.fixture
def mock_logger():
    """Create a mock logger"""
    with patch('logging.getLogger') as mock_get_logger:
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        yield mock_logger

@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return {
        'database': {
            'path': ':memory:',
            'tables': {
                'preferences': 'CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT)',
                'history': 'CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, command TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)'
            }
        },
        'voice': {
            'enabled': False,
            'voice_id': 'default',
            'rate': 150
        },
        'gui': {
            'theme': 'dark',
            'font_size': 12
        }
    }
