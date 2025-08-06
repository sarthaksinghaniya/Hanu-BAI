"""
HANU-BAI Core Brain Module
Central controller for command interpretation and system coordination
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Import core modules
from .memory import MemorySystem
from .scheduler import TaskScheduler
from .commands import CommandRouter
from .user_profile import UserProfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hanu_bai.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class JarvisEngine:
    """
    Central controller for HANU-BAI AI Assistant.
    Manages system state, command routing, and module coordination.
    """
    
    def __init__(self):
        """Initialize the core brain with all necessary components"""
        self.is_running = False
        self.current_theme = "Fairy Tail"
        self.current_voice = "Girl Soft"
        self.system_state = {
            'last_command': None,
            'last_response': None,
            'active_modules': set(),
            'system_mode': 'normal'  # normal, developer, admin
        }
        
        # Initialize core components
        self.memory = MemorySystem()
        self.scheduler = TaskScheduler()
        self.command_router = CommandRouter()
        self.user_profile = UserProfile()
        
        # Load system state from memory
        self._load_system_state()
        logger.info("HANU-BAI Brain initialized")
    
    def _load_system_state(self):
        """Load system state from persistent storage"""
        try:
            saved_state = self.memory.retrieve('system_state')
            if saved_state:
                self.system_state.update(saved_state)
        except Exception as e:
            logger.error(f"Error loading system state: {e}")
    
    def _save_system_state(self):
        """Save current system state to persistent storage"""
        try:
            self.memory.store('system_state', self.system_state)
        except Exception as e:
            logger.error(f"Error saving system state: {e}")
    
    def boot_voice_mode(self) -> bool:
        """
        Initialize voice recognition and synthesis
        
        Returns:
            bool: True if voice mode started successfully
        """
        try:
            # TODO: Initialize voice recognition and synthesis
            logger.info("Voice mode initialized")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize voice mode: {e}")
            return False
    
    def start_gui(self, theme: str, voice: str):
        """
        Start the graphical user interface
        
        Args:
            theme: Name of the theme to apply
            voice: Name of the voice to use
        """
        self.current_theme = theme
        self.current_voice = voice
        logger.info(f"Starting GUI with theme: {theme}, voice: {voice}")
        # GUI initialization will be handled by the GUI module
    
    def process_command(self, command: str, **kwargs) -> str:
        """
        Process a user command and return the response
        
        Args:
            command: The command string to process
            **kwargs: Additional arguments for command processing
            
        Returns:
            str: The system's response to the command
        """
        try:
            # Update system state
            self.system_state['last_command'] = {
                'command': command,
                'timestamp': datetime.now().isoformat(),
                'context': kwargs
            }
            
            # Route the command to the appropriate handler
            response = self.command_router.route_command(command, **kwargs)
            
            # Update system state with response
            self.system_state['last_response'] = {
                'response': response,
                'timestamp': datetime.now().isoformat()
            }
            
            # Save updated state
            self._save_system_state()
            
            return response
            
        except Exception as e:
            error_msg = f"Error processing command: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return error_msg
    
    def shutdown(self):
        """Safely shut down the HANU-BAI system"""
        logger.info("Initiating system shutdown...")
        self._save_system_state()
        self.scheduler.shutdown()
        self.is_running = False
        logger.info("HANU-BAI shutdown complete")
