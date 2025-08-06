"""
Themes for HANU-BAI Application
Provides consistent styling across the application UI
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPalette, QColor, QFont

class ThemeManager:
    """Manages application themes and styling"""
    
    def __init__(self):
        self.current_theme = "Fairy Tail"
        self.themes = {
            "Fairy Tail": {
                "primary": "#8B5FBF",
                "secondary": "#A78BFA",
                "background": ["#8B5FBF", "#60A5FA"],
                "surface": "rgba(255, 255, 255, 0.95)",
                "text": "#2D3748",
                "accent": "#EC4899",
                "success": "#10B981",
                "warning": "#F59E0B",
                "error": "#EF4444"
            },
            "Ocean Breeze": {
                "primary": "#0EA5E9",
                "secondary": "#38BDF8",
                "background": ["#0EA5E9", "#06B6D4"],
                "surface": "rgba(255, 255, 255, 0.95)",
                "text": "#1E293B",
                "accent": "#10B981",
                "success": "#10B981",
                "warning": "#F59E0B",
                "error": "#EF4444"
            },
            "Sunset Glow": {
                "primary": "#F59E0B",
                "secondary": "#FBBF24",
                "background": ["#F59E0B", "#EF4444"],
                "surface": "rgba(255, 255, 255, 0.95)",
                "text": "#1F2937",
                "accent": "#8B5CF6",
                "success": "#10B981",
                "warning": "#F59E0B",
                "error": "#EF4444"
            }
        }
        
    def get_theme(self, theme_name=None):
        """Get theme by name or return current theme"""
        if theme_name and theme_name in self.themes:
            return self.themes[theme_name]
        return self.themes[self.current_theme]
    
    def get_theme_names(self):
        """Get list of available theme names"""
        return list(self.themes.keys())
    
    def set_theme(self, theme_name):
        """Set the current theme"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False

# Global theme manager instance
theme_manager = ThemeManager()

def get_theme_stylesheet(theme_name=None):
    """Generate stylesheet for the given theme"""
    theme = theme_manager.get_theme(theme_name)
    
    return f"""
        /* Main Window */
        QMainWindow {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {theme['background'][0]}, stop:1 {theme['background'][1]});
        }}
        
        /* Sidebar */
        QWidget#sidebar {{
            background: {theme['surface']};
            border-radius: 20px;
            padding: 20px;
        }}
        
        /* Buttons */
        QPushButton {{
            background-color: {theme['primary']};
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 20px;
            font-size: 14px;
            font-weight: 500;
            min-width: 120px;
        }}
        
        QPushButton:hover {{
            background-color: {theme['secondary']};
        }}
        
        QPushButton:pressed {{
            background-color: {theme['primary']};
            opacity: 0.9;
        }}
        
        /* Input Fields */
        QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
            background-color: white;
            border: 2px solid #E5E7EB;
            border-radius: 8px;
            padding: 8px 12px;
            font-size: 14px;
            selection-background-color: {theme['primary']};
        }}
        
        /* Scroll Bars */
        QScrollBar:vertical {{
            border: none;
            background: #F3F4F6;
            width: 10px;
            margin: 0px;
        }}
        
        QScrollBar::handle:vertical {{
            background: #D1D5DB;
            border-radius: 5px;
            min-height: 30px;
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        /* Tabs */
        QTabBar::tab {{
            background: #E5E7EB;
            color: #4B5563;
            padding: 8px 16px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
            margin-right: 2px;
        }}
        
        QTabBar::tab:selected, QTabBar::tab:hover {{
            background: {theme['primary']};
            color: white;
        }}
    """