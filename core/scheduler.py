"""
HANU-BAI Task Scheduler
Handles scheduling of tasks, reminders, and periodic operations
"""
import time
import threading
import queue
import logging
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Any, Optional, Union
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ScheduledTask:
    """Data class representing a scheduled task"""
    id: str
    task: Callable
    args: tuple
    kwargs: dict
    run_at: datetime
    recurring: bool = False
    interval: Optional[timedelta] = None
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    
    def should_run(self) -> bool:
        """Check if the task should run now"""
        return datetime.now() >= self.run_at
    
    def update_next_run(self):
        """Update the next run time for recurring tasks"""
        if self.recurring and self.interval:
            self.last_run = datetime.now()
            self.run_at = self.last_run + self.interval
        else:
            self.run_at = None

class TaskScheduler:
    """
    Background task scheduler for HANU-BAI.
    Handles one-time and recurring tasks with millisecond precision.
    """
    
    def __init__(self):
        """Initialize the task scheduler"""
        self._tasks: Dict[str, ScheduledTask] = {}
        self._task_queue = queue.Queue()
        self._stop_event = threading.Event()
        self._scheduler_thread = threading.Thread(
            target=self._scheduler_loop,
            name="SchedulerThread",
            daemon=True
        )
        self._worker_threads: List[threading.Thread] = []
        self._next_id = 0
        self._lock = threading.RLock()
        self._started = False
        
        # Start with a few worker threads
        self._start_workers(3)
        logger.info("Task scheduler initialized")
    
    def _start_workers(self, count: int):
        """Start worker threads to process tasks"""
        for i in range(count):
            worker = threading.Thread(
                target=self._worker_loop,
                name=f"Worker-{i+1}",
                daemon=True
            )
            worker.start()
            self._worker_threads.append(worker)
    
    def start(self):
        """Start the scheduler"""
        if not self._started:
            self._scheduler_thread.start()
            self._started = True
            logger.info("Task scheduler started")
    
    def shutdown(self, wait: bool = True):
        """
        Shut down the scheduler.
        
        Args:
            wait: If True, wait for running tasks to complete
        """
        logger.info("Shutting down task scheduler...")
        self._stop_event.set()
        
        if wait:
            # Wait for the scheduler thread to finish
            if self._scheduler_thread.is_alive():
                self._scheduler_thread.join(timeout=5.0)
            
            # Wait for worker threads to finish current tasks
            for worker in self._worker_threads:
                if worker.is_alive():
                    worker.join(timeout=2.0)
        
        logger.info("Task scheduler shut down")
    
    def _scheduler_loop(self):
        """Main scheduler loop that checks for due tasks"""
        while not self._stop_event.is_set():
            try:
                now = datetime.now()
                next_run = None
                
                with self._lock:
                    # Check all tasks to see if they should run
                    for task_id, task in list(self._tasks.items()):
                        if task.should_run():
                            # Queue the task for execution
                            self._task_queue.put(task)
                            
                            # Update next run time for recurring tasks
                            if task.recurring and task.interval:
                                task.update_next_run()
                            else:
                                # Remove one-time tasks
                                self._tasks.pop(task_id, None)
                    
                    # Find when the next task is due
                    if self._tasks:
                        next_run = min(
                            (t.run_at for t in self._tasks.values() if t.run_at is not None),
                            default=None
                        )
                
                # Sleep until the next task is due or until interrupted
                if next_run:
                    sleep_time = (next_run - datetime.now()).total_seconds()
                    sleep_time = max(0, min(sleep_time, 1.0))  # Check at least once per second
                else:
                    sleep_time = 1.0
                
                self._stop_event.wait(timeout=sleep_time)
                
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}", exc_info=True)
                time.sleep(1)  # Prevent tight loop on error
    
    def _worker_loop(self):
        """Worker thread loop that executes tasks"""
        while not self._stop_event.is_set():
            try:
                task = self._task_queue.get(timeout=1.0)
                if task is None:  # Sentinel value
                    break
                
                try:
                    # Execute the task
                    task.task(*task.args, **task.kwargs)
                except Exception as e:
                    logger.error(f"Error executing task {task.id}: {e}", exc_info=True)
                finally:
                    self._task_queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error in worker loop: {e}", exc_info=True)
    
    def _generate_id(self) -> str:
        """Generate a unique task ID"""
        with self._lock:
            self._next_id += 1
            return f"task_{self._next_id}"
    
    def schedule_task(
        self,
        task: Callable,
        when: Union[datetime, timedelta],
        *args,
        recurring: bool = False,
        interval: Optional[Union[float, timedelta]] = None,
        **kwargs
    ) -> str:
        """
        Schedule a task to run at a specific time or after a delay.
        
        Args:
            task: The callable to execute
            when: When to run the task (datetime) or delay (timedelta/seconds)
            *args: Positional arguments to pass to the task
            recurring: Whether this is a recurring task
            interval: For recurring tasks, time between runs (timedelta or seconds)
            **kwargs: Keyword arguments to pass to the task
            
        Returns:
            str: Task ID that can be used to cancel the task
        """
        task_id = self._generate_id()
        now = datetime.now()
        
        if isinstance(when, (int, float)):
            when = timedelta(seconds=when)
        
        if isinstance(when, timedelta):
            run_at = now + when
        elif isinstance(when, datetime):
            run_at = when
        else:
            raise ValueError("'when' must be a datetime or timedelta")
        
        # Convert interval to timedelta if it's a number
        if interval is not None and not isinstance(interval, timedelta):
            interval = timedelta(seconds=interval)
        
        task_obj = ScheduledTask(
            id=task_id,
            task=task,
            args=args,
            kwargs=kwargs,
            run_at=run_at,
            recurring=recurring,
            interval=interval,
            next_run=run_at
        )
        
        with self._lock:
            self._tasks[task_id] = task_obj
        
        logger.debug(f"Scheduled task {task_id} to run at {run_at}")
        return task_id
    
    def set_reminder(
        self,
        message: str,
        when: Union[datetime, timedelta],
        reminder_id: Optional[str] = None
    ) -> str:
        """
        Set a reminder that will display a message at a specific time.
        
        Args:
            message: The reminder message to display
            when: When to show the reminder (datetime) or delay (timedelta/seconds)
            reminder_id: Optional custom ID for the reminder
            
        Returns:
            str: Reminder ID that can be used to cancel the reminder
        """
        if not reminder_id:
            reminder_id = f"reminder_{self._generate_id()}"
        
        def show_reminder(msg):
            # TODO: Replace with actual GUI notification
            print(f"\n🔔 REMINDER: {msg}\n")
        
        self.schedule_task(
            show_reminder,
            when=when,
            msg=message,
            task_id=reminder_id
        )
        
        return reminder_id
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a scheduled task.
        
        Args:
            task_id: ID of the task to cancel
            
        Returns:
            bool: True if the task was found and cancelled, False otherwise
        """
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                logger.debug(f"Cancelled task {task_id}")
                return True
            return False
    
    def get_scheduled_tasks(self) -> List[Dict[str, Any]]:
        """
        Get information about all scheduled tasks.
        
        Returns:
            List of dictionaries containing task information
        """
        with self._lock:
            return [
                {
                    'id': task.id,
                    'task': task.task.__name__,
                    'run_at': task.run_at.isoformat() if task.run_at else None,
                    'recurring': task.recurring,
                    'interval': task.interval.total_seconds() if task.interval else None,
                    'last_run': task.last_run.isoformat() if task.last_run else None,
                    'next_run': task.next_run.isoformat() if task.next_run else None
                }
                for task in self._tasks.values()
            ]
    
    def run_every(
        self,
        interval: Union[float, timedelta],
        task: Callable,
        *args,
        **kwargs
    ) -> str:
        """
        Schedule a task to run repeatedly at fixed intervals.
        
        Args:
            interval: Time between runs (in seconds or as timedelta)
            task: The callable to execute
            *args: Positional arguments to pass to the task
            **kwargs: Keyword arguments to pass to the task
            
        Returns:
            str: Task ID that can be used to cancel the task
        """
        return self.schedule_task(
            task=task,
            when=interval,
            *args,
            recurring=True,
            interval=interval,
            **kwargs
        )
