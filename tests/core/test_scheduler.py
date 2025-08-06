"""
Unit tests for the scheduler module.
"""
import time
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta

from core.scheduler import TaskScheduler, Task

class TestTaskScheduler:
    """Test cases for the TaskScheduler class."""
    
    @pytest.fixture(autouse=True)
    def setup_scheduler(self):
        """Set up a clean scheduler for each test."""
        self.scheduler = TaskScheduler()
        yield
        self.scheduler.shutdown()
    
    def test_schedule_one_time_task(self):
        """Test scheduling a one-time task."""
        mock_callback = MagicMock()
        task_id = self.scheduler.schedule_task(
            name="test_task",
            callback=mock_callback,
            delay_seconds=0.1,
            args=("arg1", 2),
            kwargs={"key": "value"}
        )
        
        # Task should not have run yet
        mock_callback.assert_not_called()
        
        # Wait for the task to run
        time.sleep(0.2)
        
        # Task should have run once with correct arguments
        mock_callback.assert_called_once_with("arg1", 2, key="value")
        
        # Task should be removed after execution
        assert task_id not in self.scheduler.get_scheduled_tasks()
    
    def test_schedule_recurring_task(self):
        """Test scheduling a recurring task."""
        mock_callback = MagicMock()
        task_id = self.scheduler.schedule_task(
            name="recurring_task",
            callback=mock_callback,
            interval_seconds=0.1,
            recurring=True
        )
        
        # Let the task run a few times
        time.sleep(0.35)  # Should run ~3 times
        
        # Task should have run multiple times
        assert mock_callback.call_count >= 2
        
        # Cancel the task
        self.scheduler.cancel_task(task_id)
        
        # Task should be removed
        assert task_id not in self.scheduler.get_scheduled_tasks()
    
    def test_task_priority(self):
        """Test task priority ordering."""
        results = []
        
        def add_result(value):
            results.append(value)
        
        # Schedule tasks with different priorities
        self.scheduler.schedule_task(
            name="low_priority",
            callback=lambda: add_result("low"),
            delay_seconds=0.1,
            priority=3
        )
        
        self.scheduler.schedule_task(
            name="high_priority",
            callback=lambda: add_result("high"),
            delay_seconds=0.1,
            priority=1
        )
        
        # Wait for tasks to run
        time.sleep(0.2)
        
        # Higher priority task should run first
        assert results == ["high", "low"]
    
    def test_task_exception_handling(self, caplog):
        """Test that task exceptions are caught and logged."""
        def failing_task():
            raise ValueError("Task failed")
        
        self.scheduler.schedule_task(
            name="failing_task",
            callback=failing_task,
            delay_seconds=0.1
        )
        
        # Wait for task to run
        time.sleep(0.2)
        
        # Exception should be logged
        assert "Error executing task 'failing_task'" in caplog.text
    
    def test_reminder(self):
        """Test scheduling a reminder."""
        mock_callback = MagicMock()
        reminder_time = datetime.now() + timedelta(seconds=0.1)
        
        self.scheduler.schedule_reminder(
            name="test_reminder",
            callback=mock_callback,
            reminder_time=reminder_time,
            message="Test reminder"
        )
        
        # Wait for reminder to trigger
        time.sleep(0.2)
        
        # Callback should be called with the reminder message
        mock_callback.assert_called_once_with("Test reminder")
    
    def test_shutdown(self):
        """Test scheduler shutdown behavior."""
        mock_callback = MagicMock()
        
        # Schedule a task that would run after shutdown
        self.scheduler.schedule_task(
            name="delayed_task",
            callback=mock_callback,
            delay_seconds=0.2
        )
        
        # Shutdown before task can run
        self.scheduler.shutdown()
        
        # Wait to ensure task would have run
        time.sleep(0.3)
        
        # Callback should not have been called
        mock_callback.assert_not_called()
