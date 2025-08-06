"""
HANU-BAI Main GUI Application
Modern PyQt5 interface with gradient backgrounds and smooth animations
"""
import sys
import os
import logging
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from typing import Optional, Callable, Dict, Any, List

# Import core services
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.ai_service import AIService
from core.voice_service import VoiceService
from config import *
from .themes import theme_manager, get_theme_stylesheet

logger = logging.getLogger(__name__)

class ModernButton(QPushButton):
    """Custom button with modern styling and animations"""
    
    def __init__(self, text: str, icon: str = "", parent=None, style: str = "primary"):
        super().__init__(parent)
        self.setText(f"{icon} {text}" if icon else text)
        self.style_type = style
        self.setCursor(Qt.PointingHandCursor)
        self.setProperty("class", "modern-button")
        self.setMinimumHeight(40)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.update_style()
    
    def update_style(self, theme_name=None):
        """Update button style based on current theme"""
        theme = theme_manager.get_theme(theme_name)
        
        if self.style_type == "primary":
            bg_color = theme["primary"]
            hover_color = theme["secondary"]
            text_color = "white"
        elif self.style_type == "secondary":
            bg_color = theme["surface"]
            hover_color = "#F3F4F6"
            text_color = theme["text"]
        else:  # accent
            bg_color = theme["accent"]
            hover_color = theme["primary"]
            text_color = "white"
            
        style = f"""
            QPushButton {{
                background-color: {bg_color};
                color: {text_color};
                border: none;
                border-radius: 12px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 500;
                text-align: center;
                min-width: 120px;
                transition: all 0.2s ease;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
                transform: translateY(-2px);
            }}
            QPushButton:pressed {{
                transform: translateY(0);
                opacity: 0.9;
            }}
        """
        self.setStyleSheet(style)

class GradientWidget(QWidget):
    """Widget with gradient background and rounded corners"""
    
    def __init__(self, theme_name: str = None, parent=None):
        super().__init__(parent)
        self.theme_name = theme_name or DEFAULT_THEME
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setObjectName("gradientWidget")
    
    def set_theme(self, theme_name: str):
        """Update the gradient theme"""
        self.theme_name = theme_name
        self.update()
    
    def paintEvent(self, event):
        """Paint the gradient background with rounded corners"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get gradient colors from theme
        theme = theme_manager.get_theme(self.theme_name)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        
        if isinstance(theme["background"], list):
            colors = theme["background"]
            for i, color in enumerate(colors):
                gradient.setColorAt(i / (len(colors) - 1), QColor(color))
        else:
            gradient.setColorAt(0, QColor(theme["background"]))
            gradient.setColorAt(1, QColor(theme["primary"]))
        
        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 20, 20)
        
        # Fill with gradient
        painter.fillPath(path, gradient)

class AppWindow(QMainWindow):
    """Main application window for HANU-BAI"""
    
    def __init__(self):
        super().__init__()
        self.ai_service = AIService()
        self.voice_service = VoiceService()
        self.current_theme = DEFAULT_THEME
        self.current_voice = DEFAULT_VOICE
        self.is_voice_active = False
        self.modules: Dict[str, QWidget] = {}
        
        # Setup logging
        self.setup_logging()
        
        # Set application style
        self.setStyleSheet(get_theme_stylesheet())
        
        # Initialize UI
        self.init_ui()
        
        # Connect signals
        self.connect_signals()
        
        # Show welcome message
        self.show_welcome_message()
        
        logger.info("HANU-BAI GUI initialized successfully")
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(LOG_FILE),
                logging.StreamHandler()
            ]
        )
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle(f"{APP_NAME} — Smart Learning Assistant")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        
        # Set window icon
        self.setWindowIcon(QIcon())
        
        # Create central widget with gradient background
        self.central_widget = GradientWidget(DEFAULT_THEME)
        self.central_widget.setObjectName("mainWindow")
        self.setCentralWidget(self.central_widget)
        
        # Create main layout with proper spacing
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.create_main_content()
        
        # Apply theme
        self.apply_theme(self.current_theme)
    
    def create_sidebar(self):
        """Create the left sidebar with modules and profile"""
        # Create sidebar widget with rounded corners and shadow
        sidebar_widget = QWidget()
        sidebar_widget.setObjectName("sidebar")
        sidebar_widget.setFixedWidth(300)
        
        # Main sidebar layout
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(20)
        
        # Profile section with improved styling
        profile_frame = QFrame()
        profile_frame.setObjectName("profileFrame")
        profile_frame.setMinimumHeight(120)
        
        profile_layout = QVBoxLayout(profile_frame)
        profile_layout.setContentsMargins(15, 15, 15, 15)
        profile_layout.setSpacing(10)
        
        # Profile picture with shadow effect
        profile_pic_container = QWidget()
        profile_pic_layout = QVBoxLayout(profile_pic_container)
        profile_pic_layout.setContentsMargins(0, 0, 0, 0)
        profile_pic_layout.setAlignment(Qt.AlignCenter)
        
        self.profile_pic = QLabel("🤖")
        self.profile_pic.setAlignment(Qt.AlignCenter)
        self.profile_pic.setStyleSheet("""
            QLabel {
                font-size: 48px;
                background: white;
                border-radius: 50%;
                width: 80px;
                height: 80px;
                display: flex;
                align-items: center;
                justify-content: center;
                margin: 0 auto;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
        """)
        
        profile_pic_layout.addWidget(self.profile_pic)
        
        # User info with better typography
        self.user_label = QLabel("Guest User")
        self.user_label.setAlignment(Qt.AlignCenter)
        self.user_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: #1F2937;
                margin-top: 8px;
            }
        """)
        
        self.status_label = QLabel("Online")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #10B981;
                background: rgba(16, 185, 129, 0.1);
                border-radius: 12px;
                padding: 2px 10px;
                margin-top: 4px;
                display: inline-block;
            }
        """)
        
        profile_layout.addWidget(profile_pic_container)
        profile_layout.addWidget(self.user_label)
        profile_layout.addWidget(self.status_label, 0, Qt.AlignCenter)
        
        # Add profile frame to sidebar
        sidebar_layout.addWidget(profile_frame)
        
        # Modules section with better spacing
        modules_container = QWidget()
        modules_layout = QVBoxLayout(modules_container)
        modules_layout.setContentsMargins(0, 0, 0, 0)
        modules_layout.setSpacing(12)
        
        modules_label = QLabel("MODULES")
        modules_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: 600;
                color: #6B7280;
                letter-spacing: 0.5px;
                text-transform: uppercase;
                margin-bottom: 8px;
            }
        """)
        
        modules_layout.addWidget(modules_label)
        
        # Create module buttons with icons and better styling
        self.module_buttons = {}
        for module in MODULES:
            btn = ModernButton(
                text=module["name"],
                icon=module["icon"],
                style="secondary"
            )
            btn.setToolTip(module["description"])
            btn.setProperty("module", module["name"])
            btn.clicked.connect(lambda checked, m=module: self.handle_module_click(m))
            self.module_buttons[module["name"]] = btn
            modules_layout.addWidget(btn)
        
        # Add scroll area for modules
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setWidget(modules_container)
        
        sidebar_layout.addWidget(scroll_area)
        
        # Settings section at the bottom
        settings_frame = QFrame()
        settings_layout = QVBoxLayout(settings_frame)
        settings_layout.setContentsMargins(0, 10, 0, 0)
        settings_layout.setSpacing(12)
        
        settings_label = QLabel("SETTINGS")
        settings_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: 600;
                color: #6B7280;
                letter-spacing: 0.5px;
                text-transform: uppercase;
                margin-bottom: 4px;
            }
        """)
        
        # Theme selector with better styling
        theme_container = QWidget()
        theme_layout = QHBoxLayout(theme_container)
        theme_layout.setContentsMargins(0, 0, 0, 0)
        theme_layout.setSpacing(8)
        
        theme_icon = QLabel("🎨")
        theme_icon.setStyleSheet("font-size: 16px;")
        
        theme_label = QLabel("Theme:")
        theme_label.setStyleSheet("font-size: 13px; color: #4B5563;")
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(theme_manager.get_theme_names())
        self.theme_combo.setCurrentText(self.current_theme)
        self.theme_combo.setStyleSheet("""
            QComboBox {
                padding: 6px 12px;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
                background: white;
                font-size: 13px;
                min-width: 120px;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 8px;
            }
        """)
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        
        theme_layout.addWidget(theme_icon)
        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_combo, 1)
        
        settings_layout.addWidget(settings_label)
        settings_layout.addWidget(theme_container)
        
        # Add settings to sidebar
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(settings_frame)
        
        # Add sidebar to main layout
        self.main_layout.addWidget(sidebar_widget)
        sidebar_layout.addLayout(theme_layout)
        
        # Voice selector
        voice_layout = QHBoxLayout()
        voice_label = QLabel("Voice:")
        voice_label.setStyleSheet("color: #2D3748;")
        self.voice_combo = QComboBox()
        self.voice_combo.addItems(VOICES)
        self.voice_combo.setCurrentText(self.current_voice)
        self.voice_combo.currentTextChanged.connect(self.change_voice)
        
        voice_layout.addWidget(voice_label)
        voice_layout.addWidget(self.voice_combo)
        sidebar_layout.addLayout(voice_layout)
        
        self.main_layout.addWidget(sidebar_widget)
    
    def create_main_content(self):
        """Create the main content area with a modern and organized layout"""
        # Create main content widget with card-like appearance
        content_widget = QWidget()
        content_widget.setObjectName("contentWidget")
        
        # Main content layout with proper spacing
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)
        
        # Create a scroll area for the content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                border: none;
                background: #F3F4F6;
                width: 8px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #D1D5DB;
                border-radius: 4px;
                min-height: 30px;
            }
        """)
        
        # Container for scrollable content
        scroll_content = QWidget()
        scroll_content.setObjectName("scrollContent")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 15, 0)  # Add right margin for scrollbar
        scroll_layout.setSpacing(20)
        
        # Welcome section with improved typography
        welcome_container = QWidget()
        welcome_layout = QVBoxLayout(welcome_container)
        welcome_layout.setContentsMargins(0, 0, 0, 0)
        welcome_layout.setSpacing(12)
        
        # Welcome header with icon
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)
        
        welcome_icon = QLabel("✨")
        welcome_icon.setStyleSheet("font-size: 28px;")
        
        self.welcome_label = QLabel("Welcome to HANU-BAI")
        self.welcome_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: 700;
                color: #111827;
                margin: 0;
            }
        """)
        
        header_layout.addWidget(welcome_icon)
        header_layout.addWidget(self.welcome_label, 1)
        header_layout.addStretch()
        
        # Welcome description with better typography
        description = QLabel(
            "HANU-BAI is your intelligent assistant with self-learning capabilities. "
            "Select a module from the sidebar to get started with powerful AI features."
        )
        description.setWordWrap(True)
        description.setStyleSheet("""
            QLabel {
                color: #4B5563;
                font-size: 14px;
                line-height: 1.6;
                margin-bottom: 4px;
            }
        """)
        
        # Add a subtle separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("color: #E5E7EB; margin: 12px 0;")
        
        # Add welcome widgets to layout
        welcome_layout.addWidget(header_container)
        welcome_layout.addWidget(description)
        welcome_layout.addWidget(separator)
        
        # Add welcome section to scroll area
        scroll_layout.addWidget(welcome_container)
        
        # Main output area for chat/messages
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        self.output_area.setObjectName("outputArea")
        self.output_area.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
                padding: 20px;
                font-size: 14px;
                line-height: 1.6;
                color: #2D3748;
                selection-background-color: #E9D5FF;
                selection-color: #000000;
            }
            QScrollBar:vertical {
                border: none;
                background: #F9FAFB;
                width: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #E5E7EB;
                border-radius: 3px;
                min-height: 20px;
            }
        """)
        scroll_layout.addWidget(self.output_area, 1)  # Allow output area to expand
        
        # Input area with modern design
        input_container = QWidget()
        input_container.setObjectName("inputContainer")
        input_layout = QVBoxLayout(input_container)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(8)
        
        # Input field container with shadow effect
        input_field_container = QWidget()
        input_field_container.setObjectName("inputFieldContainer")
        input_field_container.setStyleSheet("""
            QWidget#inputFieldContainer {
                background: white;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
                padding: 2px;
            }
        """)
        
        # Add shadow effect to input container
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 25))
        shadow.setOffset(0, 2)
        input_field_container.setGraphicsEffect(shadow)
        
        inner_input_layout = QHBoxLayout(input_field_container)
        inner_input_layout.setContentsMargins(8, 8, 8, 8)
        inner_input_layout.setSpacing(8)
        
        # Voice button with modern styling
        self.voice_btn = QPushButton("🎤")
        self.voice_btn.setObjectName("voiceButton")
        self.voice_btn.setFixedSize(44, 44)
        self.voice_btn.setCursor(Qt.PointingHandCursor)
        self.voice_btn.setStyleSheet("""
            QPushButton#voiceButton {
                background: linear-gradient(135deg, #8B5CF6, #EC4899);
                border: none;
                border-radius: 12px;
                font-size: 18px;
                color: white;
                padding: 0;
            }
            QPushButton#voiceButton:hover {
                background: linear-gradient(135deg, #7C3AED, #DB2777);
            }
            QPushButton#voiceButton:pressed {
                background: linear-gradient(135deg, #6D28D9, #BE185D);
                padding: 1px 0 0 1px;
            }
        """)
        self.voice_btn.clicked.connect(self.toggle_voice_input)
        
        # Text input with modern styling
        self.text_input = QLineEdit()
        self.text_input.setObjectName("textInput")
        self.text_input.setPlaceholderText("Ask me anything...")
        self.text_input.setStyleSheet("""
            QLineEdit#textInput {
                border: 1px solid #E5E7EB;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 14px;
                color: #111827;
                background: white;
                selection-background-color: #E9D5FF;
            }
            QLineEdit#textInput:focus {
                border: 1px solid #8B5CF6;
                outline: none;
            }
        """)
        self.text_input.returnPressed.connect(self.send_text_input)
        
        # Send button with icon
        self.send_btn = QPushButton("➜")
        self.send_btn.setObjectName("sendButton")
        self.send_btn.setFixedSize(44, 44)
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.setStyleSheet("""
            QPushButton#sendButton {
                background: #8B5CF6;
                border: none;
                border-radius: 12px;
                font-size: 18px;
                color: white;
                padding: 0;
            }
            QPushButton#sendButton:hover {
                background: #7C3AED;
            }
            QPushButton#sendButton:pressed {
                background: #6D28D9;
                padding: 1px 0 0 1px;
            }
        """)
        self.send_btn.clicked.connect(self.send_text_input)
        
        # Add widgets to input layout
        inner_input_layout.addWidget(self.voice_btn)
        inner_input_layout.addWidget(self.text_input, 1)
        inner_input_layout.addWidget(self.send_btn)
        
        # Add input container to main input layout
        input_layout.addWidget(input_field_container)
        
        # Add a subtle hint about voice commands
        hint_label = QLabel("Tip: Click the microphone or press and hold the spacebar to speak")
        hint_label.setStyleSheet("""
            QLabel {
                color: #6B7280;
                font-size: 12px;
                font-style: italic;
                padding-left: 4px;
            }
        """)
        input_layout.addWidget(hint_label)
        
        # Add input container to scroll layout
        scroll_layout.addWidget(input_container)
        
        # Set the scroll content widget
        scroll_area.setWidget(scroll_content)
        
        # Add scroll area to main content layout
        content_layout.addWidget(scroll_area)
        
        # Add content widget to main layout with stretch factor
        self.main_layout.addWidget(content_widget, 1)  # Allow content to expand
    
    def connect_signals(self):
        """Connect UI signals to handlers"""
        pass
    
    def show_welcome_message(self):
        """Display welcome message"""
        welcome_text = f"""
        <div style="text-align: center; padding: 20px;">
            <h1 style="color: #8B5FBF; margin-bottom: 10px;">🤖 Welcome to HANU-BAI!</h1>
            <p style="font-size: 16px; color: #2D3748; margin-bottom: 15px;">
                Your intelligent assistant with self-learning capabilities.
            </p>
            <p style="color: #6B7280; font-size: 14px;">
                🎯 I learn from every interaction<br>
                💬 Ask me anything using voice or text<br>
                🔧 Currently running in {'DEV' if DEV_MODE else 'PRODUCTION'} mode
            </p>
        </div>
        """
        self.output_area.setHtml(welcome_text)
    
    def handle_module_click(self, module: dict):
        """Handle module button clicks"""
        module_name = module["name"]
        icon = module["icon"]
        
        response = f"{icon} <b>{module_name}</b> activated!<br><br>"
        response += f"Description: {module['description']}<br><br>"
        
        if DEV_MODE:
            response += "<i>This is a mock response in DEV mode. Enable production mode for full functionality.</i>"
        else:
            response += "<i>Module is ready for use in production mode.</i>"
        
        self.add_message("System", response)
        logger.info(f"Module activated: {module_name}")
    
    def toggle_voice_input(self):
        """Toggle voice input on/off with comprehensive error handling"""
        try:
            # Check if voice services are properly initialized
            if not hasattr(self, 'voice_service') or not self.voice_service:
                self.add_message("System", "🔇 Voice services are not properly initialized. Please restart the application.")
                return
                
            if not hasattr(self.voice_service, 'is_available') or not self.voice_service.is_available():
                self.add_message("System", 
                    "🔊 Voice services are not available.\n\n"
                    "Please ensure:\n"
                    "1. Microphone is properly connected\n"
                    "2. Required dependencies are installed (PyAudio, pyttsx3, SpeechRecognition)\n"
                    "3. Microphone permissions are granted\n\n"
                    "Check the logs for more details."
                )
                return
            
            if self.is_voice_active:
                self.stop_voice_input()
            else:
                self.start_voice_input()
                
        except Exception as e:
            logger.error(f"Error toggling voice input: {e}", exc_info=True)
            self.add_message("System", f"❌ Error toggling voice input: {str(e)}")
    
    def start_voice_input(self):
        """Start listening for voice input"""
        self.is_voice_active = True
        self.voice_btn.setText("🔴")
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background-color: #EF4444;
                border: none;
                border-radius: 25px;
                font-size: 20px;
                color: white;
                animation: pulse 1s infinite;
            }
            QPushButton:hover {
                background-color: #DC2626;
            }
        """)
        
        self.add_message("System", "🎤 Listening... Speak now!")
        
        # Start voice recognition in a separate thread
        def voice_thread():
            text = self.voice_service.listen_once()
            if text:
                QTimer.singleShot(0, lambda: self.process_voice_input(text))
            else:
                QTimer.singleShot(0, lambda: self.add_message("System", "🎤 No voice input detected."))
            QTimer.singleShot(0, self.stop_voice_input)
        
        import threading
        threading.Thread(target=voice_thread, daemon=True).start()
    
    def stop_voice_input(self):
        """Stop voice input"""
        self.is_voice_active = False
        self.voice_btn.setText("🎤")
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background-color: #EC4899;
                border: none;
                border-radius: 25px;
                font-size: 20px;
                color: white;
            }
            QPushButton:hover {
                background-color: #DB2777;
            }
            QPushButton:pressed {
                background-color: #BE185D;
            }
        """)
    
    def process_voice_input(self, text: str):
        """Process voice input"""
        self.add_message("You (Voice)", text)
        self.get_ai_response(text)
    
    def send_text_input(self):
        """Send text input to AI"""
        text = self.text_input.text().strip()
        if not text:
            return
        
        self.add_message("You", text)
        self.text_input.clear()
        self.get_ai_response(text)
    
    def get_ai_response(self, user_input: str):
        """Get AI response and display it"""
        # Show thinking indicator
        self.add_message("HANU-BAI", "🤔 Thinking...")
        
        # Get AI response in a separate thread
        def ai_thread():
            response = self.ai_service.get_response(user_input)
            QTimer.singleShot(0, lambda: self.display_ai_response(response))
        
        import threading
        threading.Thread(target=ai_thread, daemon=True).start()
    
    def display_ai_response(self, response: str):
        """Display AI response"""
        # Remove the thinking message
        cursor = self.output_area.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.select(QTextCursor.BlockUnderCursor)
        cursor.removeSelectedText()
        
        # Add the actual response
        self.add_message("HANU-BAI", response)
        
        # Speak the response if voice is enabled
        if self.voice_service.is_available():
            self.voice_service.speak(response)
    
    def add_message(self, sender: str, message: str):
        """Add a message to the output area"""
        timestamp = datetime.now().strftime("%H:%M")
        
        # Color coding for different senders
        if sender == "You" or sender.startswith("You ("):
            color = "#2563EB"
        elif sender == "HANU-BAI":
            color = "#8B5FBF"
        else:
            color = "#6B7280"
        
        formatted_message = f"""
        <div style="margin-bottom: 15px; padding: 10px; background-color: rgba(255,255,255,0.5); border-radius: 10px;">
            <div style="font-weight: bold; color: {color}; margin-bottom: 5px;">
                {sender} <span style="font-size: 12px; color: #9CA3AF;">({timestamp})</span>
            </div>
            <div style="color: #2D3748;">{message}</div>
        </div>
        """
        
        cursor = self.output_area.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertHtml(formatted_message)
        
        # Scroll to bottom
        scrollbar = self.output_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # Log the interaction
        logger.info(f"{sender}: {message}")
    
    def change_theme(self, theme_name: str):
        """Change the application theme"""
        self.current_theme = theme_name
        self.apply_theme(theme_name)
        self.add_message("System", f"🎨 Theme changed to: {theme_name}")
    
    def change_voice(self, voice_name: str):
        """Change the TTS voice"""
        self.current_voice = voice_name
        self.voice_service.set_voice(voice_name)
        self.add_message("System", f"🗣️ Voice changed to: {voice_name}")
    
    def apply_theme(self, theme_name: str):
        """Apply the selected theme"""
        if theme_name not in THEMES:
            return
        
        theme = THEMES[theme_name]
        
        # Update gradient background
        if hasattr(self, 'central_widget'):
            if theme_name == "Fairy Tail":
                self.central_widget.colors = ["#8E70B1", "#8AA1BE"]
            elif theme_name == "Ocean Breeze":
                self.central_widget.colors = ["#0EA5E9", "#06B6D4"]
            elif theme_name == "Sunset Glow":
                self.central_widget.colors = ["#F59E0B", "#EF4444"]
            
            self.central_widget.update()
    
    def closeEvent(self, event):
        """Handle application close event"""
        logger.info("HANU-BAI application closing")
        if hasattr(self, 'voice_service'):
            self.voice_service.stop_continuous_listening()
        event.accept()
