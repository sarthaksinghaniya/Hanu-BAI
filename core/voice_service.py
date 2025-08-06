"""
Voice Service Module for HANU-BAI
Handles speech recognition and text-to-speech functionality
"""
import logging
import threading
from typing import Optional, Callable, Dict, Any
from config import VOICE_TIMEOUT, VOICE_PHRASE_TIMEOUT, DEFAULT_VOICE

# Initialize logger at the top of the file
logger = logging.getLogger(__name__)

# Try to import voice libraries with graceful fallback
try:
    import pyttsx3
    TTS_AVAILABLE = True
except (ImportError, ModuleNotFoundError) as e:
    logger.warning("Text-to-speech library not available: %s", str(e))
    TTS_AVAILABLE = False
    pyttsx3 = None

# Import speech recognition
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except (ImportError, ModuleNotFoundError) as e:
    logger.warning("Speech recognition library not available: %s", str(e))
    SR_AVAILABLE = False
    sr = None
except OSError as e:
    logger.warning("OS error initializing speech recognition: %s", str(e))
    SR_AVAILABLE = False
    sr = None

logger = logging.getLogger(__name__)

class VoiceService:
    """
    Voice service for speech recognition and text-to-speech
    """
    
    def __init__(self):
        self.recognizer = None
        self.microphone = None
        self.tts_engine = None
        self.is_listening = False
        self.current_voice = DEFAULT_VOICE
        self._initialize_services()
        
    def is_available(self) -> bool:
        """Check if voice services are available"""
        return hasattr(self, 'recognizer') and self.recognizer is not None and \
               hasattr(self, 'tts_engine') and self.tts_engine is not None
    
    def _initialize_services(self) -> None:
        """Initialize voice recognition and TTS services with comprehensive error handling"""
        # Initialize speech recognition
        if SR_AVAILABLE and sr:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300  # Minimum audio energy to consider for recording
            self.recognizer.pause_threshold = 0.8  # Seconds of non-speaking audio before a phrase is complete
            self.recognizer.non_speaking_duration = 0.5  # Seconds of non-speaking audio to keep on both sides
            
            # Initialize microphone with specific error handling
            try:
                self.microphone = sr.Microphone()
                logger.info("Microphone initialized successfully")
            except OSError as err:
                logger.error("Failed to initialize microphone: %s", str(err))
                logger.info(
                    "Please check if your microphone is properly connected "
                    "and not in use by another application."
                )
            except Exception as err:  # pylint: disable=broad-except
                logger.error("Unexpected error initializing microphone: %s", str(err))
        else:
            logger.warning(
                "Speech recognition is not available. "
                "Please check if all dependencies are installed."
            )
        
        # Initialize TTS engine
        if TTS_AVAILABLE and pyttsx3:
            try:
                self.tts_engine = pyttsx3.init()
                self._configure_voice(DEFAULT_VOICE)
                logger.info("TTS engine initialized successfully")
            except Exception as err:  # pylint: disable=broad-except
                logger.error("Failed to initialize TTS engine: %s", str(err))
                logger.info(
                    "Please ensure pyttsx3 is properly installed "
                    "and you have a working audio output device."
                )
        else:
            logger.warning(
                "Text-to-speech is not available. "
                "Please check if pyttsx3 is installed."
            )
    
    def _configure_voice(self, voice_name: str = DEFAULT_VOICE):
        """Configure TTS voice settings"""
        if not self.tts_engine:
            return
        
        try:
            voices = self.tts_engine.getProperty('voices')
            
            # Voice selection based on current_voice setting
            if self.current_voice == "Girl Soft" and len(voices) > 1:
                # Try to find a female voice
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                else:
                    self.tts_engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)
            
            elif self.current_voice == "Male Professional" and len(voices) > 0:
                # Try to find a male voice
                for voice in voices:
                    if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                else:
                    self.tts_engine.setProperty('voice', voices[0].id)
            
            # Set speech rate and volume
            self.tts_engine.setProperty('rate', 180)  # Speed of speech
            self.tts_engine.setProperty('volume', 0.8)  # Volume level (0.0 to 1.0)
            
        except Exception as e:
            logger.error(f"Failed to configure voice: {e}")
    
    def set_voice(self, voice_name: str):
        """
        Change the TTS voice
        
        Args:
            voice_name: Name of the voice to use
        """
        self.current_voice = voice_name
        self._configure_voice()
        logger.info(f"Voice changed to: {voice_name}")
    
    def speak(self, text: str):
        """
        Convert text to speech
        
        Args:
            text: Text to speak
        """
        if not self.tts_engine:
            logger.warning("TTS engine not available")
            return
        
        try:
            # Run TTS in a separate thread to avoid blocking
            def speak_thread():
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            
            thread = threading.Thread(target=speak_thread, daemon=True)
            thread.start()
            
        except Exception as e:
            logger.error(f"TTS error: {e}")
    
    def listen_once(self, callback: Optional[Callable[[str], None]] = None) -> Optional[str]:
        """
        Listen for a single voice command
        
        Args:
            callback: Optional callback function to call with the result
            
        Returns:
            Recognized text or None if failed
        """
        if not self.microphone:
            logger.warning("Microphone not available")
            return None
        
        try:
            with self.microphone as source:
                logger.info("Listening for voice input...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=VOICE_TIMEOUT, 
                    phrase_time_limit=VOICE_PHRASE_TIMEOUT
                )
            
            logger.info("Processing voice input...")
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Voice input recognized: {text}")
            
            if callback:
                callback(text)
            
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("Voice input timeout")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand voice input")
            return None
        except sr.RequestError as e:
            logger.error(f"Voice recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"Voice recognition error: {e}")
            return None
    
    def start_continuous_listening(self, callback: Callable[[str], None]):
        """
        Start continuous voice recognition in background
        
        Args:
            callback: Function to call with recognized text
        """
        if self.is_listening:
            return
        
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                try:
                    text = self.listen_once()
                    if text and callback:
                        callback(text)
                except Exception as e:
                    logger.error(f"Continuous listening error: {e}")
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        logger.info("Started continuous voice listening")
    
    def stop_continuous_listening(self):
        """Stop continuous voice recognition"""
        self.is_listening = False
        logger.info("Stopped continuous voice listening")
    
    def is_available(self) -> bool:
        """Check if voice services are available"""
        return self.microphone is not None and self.tts_engine is not None
