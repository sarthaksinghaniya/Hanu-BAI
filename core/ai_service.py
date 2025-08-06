"""
AI Service Module for HANU-BAI
Handles OpenAI API integration with dev/prod mode support
"""
import logging
import openai
from typing import Optional
from config import DEV_MODE, OPENAI_API_KEY

logger = logging.getLogger(__name__)

class AIService:
    """
    AI Service class that handles OpenAI API calls with fallback to mock responses
    """
    
    def __init__(self):
        self.client = None
        self.is_initialized = False
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client if API key is available and not in dev mode"""
        if not DEV_MODE and OPENAI_API_KEY:
            try:
                openai.api_key = OPENAI_API_KEY
                self.client = openai
                self.is_initialized = True
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                self.is_initialized = False
        else:
            logger.info("Running in DEV_MODE or no API key - using mock responses")
            self.is_initialized = False
    
    def get_response(self, prompt: str, context: str = "") -> str:
        """
        Get AI response for the given prompt
        
        Args:
            prompt: User's input/question
            context: Additional context for the AI
            
        Returns:
            AI response string
        """
        if DEV_MODE or not self.is_initialized:
            return self._get_mock_response(prompt)
        
        try:
            # Prepare the conversation
            messages = [
                {
                    "role": "system", 
                    "content": "You are HANU-BAI, a helpful AI assistant with self-learning capabilities. Be friendly, informative, and concise."
                }
            ]
            
            if context:
                messages.append({"role": "system", "content": f"Context: {context}"})
            
            messages.append({"role": "user", "content": prompt})
            
            # Make API call
            response = self.client.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._get_mock_response(prompt, error=True)
    
    def _get_mock_response(self, prompt: str, error: bool = False) -> str:
        """
        Generate mock responses for development mode
        
        Args:
            prompt: User's input
            error: Whether this is an error fallback
            
        Returns:
            Mock response string
        """
        if error:
            return f"🔧 (API Error - Mock Mode) I would help you with: '{prompt}'"
        
        # Simple mock responses based on keywords
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['hello', 'hi', 'hey']):
            return "👋 Hello! I'm HANU-BAI, your AI assistant. How can I help you today?"
        
        elif any(word in prompt_lower for word in ['file', 'folder', 'directory']):
            return "📁 (Mock) I would help you manage files and directories. This feature will be available in production mode."
        
        elif any(word in prompt_lower for word in ['web', 'website', 'crawl']):
            return "🌐 (Mock) I would crawl websites and extract information for you. This requires production mode."
        
        elif any(word in prompt_lower for word in ['github', 'git', 'repository']):
            return "🐙 (Mock) I would search GitHub repositories and help with version control. Available in production mode."
        
        elif any(word in prompt_lower for word in ['ticket', 'book', 'reservation']):
            return "🎫 (Mock) I would help you book tickets and make reservations. This feature needs production mode."
        
        elif any(word in prompt_lower for word in ['error', 'debug', 'fix', 'problem']):
            return "🔧 (Mock) I would analyze and help solve your coding errors. Full debugging available in production mode."
        
        elif any(word in prompt_lower for word in ['weather', 'temperature']):
            return "🌤️ (Mock) I would check the weather for you. Weather data requires production mode with API access."
        
        elif any(word in prompt_lower for word in ['time', 'date', 'clock']):
            from datetime import datetime
            current_time = datetime.now().strftime("%I:%M %p on %B %d, %Y")
            return f"🕐 The current time is {current_time}"
        
        else:
            return f"🤖 (Mock Mode) I would respond to: '{prompt}'. Enable production mode with API keys for full functionality!"
    
    def is_production_ready(self) -> bool:
        """Check if the service is ready for production use"""
        return self.is_initialized and not DEV_MODE
