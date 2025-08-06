"""
HANU-BAI AI Assistant - Main Entry Point
A modern voice-enabled AI assistant with beautiful GUI
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.app_window import AppWindow
from config import DEV_MODE


def main():
    """
    Main entry point for HANU-BAI application
    """
    # Create QApplication
    app = QApplication(sys.argv)
    app.setApplicationName("HANU-BAI")
    app.setApplicationVersion("1.0.0")

    # Enable high DPI scaling
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    # Print startup info (Windows-safe)
    print("\n" + "=" * 50)
    print("[ROBOT] HANU-BAI AI Assistant Starting...")
    print(f"[INFO] Mode: {'DEVELOPMENT' if DEV_MODE else 'PRODUCTION'}")
    print("[GUI] Loading beautiful interface...")
    print("=" * 50 + "\n")

    # Create and show main window
    window = AppWindow()
    window.show()

    # Start the application event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
