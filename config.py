"""
Configuration settings for HANU-BAI AI Assistant
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Development/Production Mode Toggle
DEV_MODE = True  # Set to False for production mode

# API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# Application Settings
APP_NAME = "HANU-BAI"
APP_VERSION = "1.0.0"
DEFAULT_THEME = "Fairy Tail"
DEFAULT_VOICE = "Girl Soft"

# GUI Settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 800
MIN_WINDOW_HEIGHT = 600

# Voice Settings
VOICE_TIMEOUT = 5  # seconds
VOICE_PHRASE_TIMEOUT = 1  # seconds

# Logging Configuration
LOG_FILE = "hanu_bai.log"
LOG_LEVEL = "INFO"

# Available Themes
THEMES = {
    "Fairy Tail": {
        "primary": "#8B5FBF",
        "secondary": "#A78BFA", 
        "background": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8B5FBF, stop:1 #60A5FA)",
        "surface": "rgba(255, 255, 255, 0.9)",
        "text": "#2D3748",
        "accent": "#EC4899"
    },
    "Ocean Breeze": {
        "primary": "#0EA5E9",
        "secondary": "#38BDF8",
        "background": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0EA5E9, stop:1 #06B6D4)",
        "surface": "rgba(255, 255, 255, 0.9)",
        "text": "#1E293B",
        "accent": "#10B981"
    },
    "Sunset Glow": {
        "primary": "#F59E0B",
        "secondary": "#FBBF24",
        "background": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F59E0B, stop:1 #EF4444)",
        "surface": "rgba(255, 255, 255, 0.9)",
        "text": "#1F2937",
        "accent": "#8B5CF6"
    }
}

# Available Voices
VOICES = ["Girl Soft", "Male Professional", "Neutral Calm"]

# Module Configuration
MODULES = [
    {"name": "File Explorer", "icon": "📁", "description": "Browse and manage files"},
    {"name": "Web Crawler", "icon": "🌐", "description": "Extract web information"},
    {"name": "GitHub Search", "icon": "🐙", "description": "Search GitHub repositories"},
    {"name": "Ticket Booking", "icon": "🎫", "description": "Book tickets and events"},
    {"name": "AI Sync", "icon": "🤖", "description": "Sync with AI services"},
    {"name": "Error Solver", "icon": "🔧", "description": "Debug and solve errors"}
]
