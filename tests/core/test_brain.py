"""
Unit tests for the brain module.
"""
import pytest
import time
from unittest.mock import MagicMock, patch, call, ANY
from datetime import datetime, timedelta

from core.brain import HANUBrain
from core.memory import Memory
from core.scheduler import TaskScheduler
from core.commands import CommandRouter

class TestHANUBrain:
    """Test cases for the HANUBrain class."""
    
    @pytest.fixture
    def mock_components(self):
        """Create mock components for testing."""
        with patch('core.memory.Memory') as mock_memory, \
             patch('core.scheduler.TaskScheduler') as mock_scheduler, \
             patch('core.commands.CommandRouter') as mock_router:
            
            # Set up mock components
            mock_memory.return_value = MagicMock(spec=Memory)
            mock_scheduler.return_value = MagicMock(spec=TaskScheduler)
            mock_router.return_value = MagicMock(spec=CommandRouter)
            
            yield {
                'memory': mock_memory.return_value,
                'scheduler': mock_scheduler.return_value,
                'router': mock_router.return_value
            }
    
    def test_initialization(self, mock_components):
        """Test that the brain initializes all components correctly."""
        # Initialize the brain
        brain = HANUBrain()
        
        # Verify components were created
        assert hasattr(brain, 'memory')
        assert hasattr(brain, 'scheduler')
        assert hasattr(brain, 'command_router')
        
        # Verify initialization methods were called
        mock_components['memory'].load_state.assert_called_once()
        mock_components['scheduler'].start.assert_called_once()
    
    def test_process_command(self, mock_components):
        """Test command processing flow."""
        # Set up test data
        test_command = "test_command arg1 arg2"
        test_context = {"user": "testuser", "authenticated": True}
        expected_response = "Command executed successfully"
        
        # Configure mock router
        mock_components['router'].route_command.return_value = expected_response
        
        # Initialize brain and process command
        brain = HANUBrain()
        response = brain.process_command(test_command, **test_context)
        
        # Verify command was routed correctly
        mock_components['router'].route_command.assert_called_once_with(
            test_command, **test_context
        )
        
        # Verify response is returned as-is
        assert response == expected_response
    
    def test_schedule_task(self, mock_components):
        """Test task scheduling."""
        # Test data
        test_task = {
            "name": "test_task",
            "callback": lambda: None,
            "delay_seconds": 10,
            "recurring": False,
            "priority": 1
        }
        
        # Initialize brain and schedule task
        brain = HANUBrain()
        task_id = brain.schedule_task(**test_task)
        
        # Verify task was scheduled
        mock_components['scheduler'].schedule_task.assert_called_once_with(
            name=test_task["name"],
            callback=test_task["callback"],
            delay_seconds=test_task["delay_seconds"],
            recurring=test_task["recurring"],
            priority=test_task["priority"]
        )
    
    def test_shutdown(self, mock_components):
        """Test system shutdown procedure."""
        # Initialize brain and shut down
        brain = HANUBrain()
        brain.shutdown()
        
        # Verify shutdown sequence
        mock_components['scheduler'].shutdown.assert_called_once()
        mock_components['memory'].save_state.assert_called_once()
        mock_components['memory'].close.assert_called_once()
    
    def test_context_manager(self, mock_components):
        """Test the context manager interface."""
        with HANUBrain() as brain:
            # Verify components were initialized
            assert hasattr(brain, 'memory')
            assert hasattr(brain, 'scheduler')
            
            # Verify initialization methods were called
            mock_components['memory'].load_state.assert_called_once()
            mock_components['scheduler'].start.assert_called_once()
        
        # Verify shutdown was called when exiting context
        mock_components['scheduler'].shutdown.assert_called_once()
        mock_components['memory'].save_state.assert_called_once()
        mock_components['memory'].close.assert_called_once()
    
    def test_voice_mode_initialization(self, mock_components):
        """Test voice mode initialization."""
        with patch('pyttsx3.init') as mock_tts_init, \
             patch('speech_recognition.Recognizer') as mock_recognizer:
            
            # Initialize brain with voice mode
            brain = HANUBrain()
            
            # Verify voice components were initialized
            mock_tts_init.assert_called_once()
            mock_recognizer.assert_called_once()
    
    def test_register_module(self, mock_components):
        """Test module registration."""
        # Create a test module
        test_module = MagicMock()
        test_module.COMMANDS = [
            {"name": "test_cmd", "handler": lambda: None, "description": "Test command"}
        ]
        
        # Initialize brain and register module
        brain = HANUBrain()
        brain.register_module(test_module)
        
        # Verify module's register method was called
        test_module.register.assert_called_once_with(brain)
        
        # Verify commands were registered
        mock_components['router'].register_command.assert_called_once_with(
            name="test_cmd",
            handler=ANY,
            description="Test command"
        )
