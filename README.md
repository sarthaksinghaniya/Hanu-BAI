# 🤖 HANU-BAI - Smart Learning AI Assistant

A beautiful, modern voice-enabled AI assistant with self-learning capabilities, built with Python and PyQt5.

![HANU-BAI Interface](https://img.shields.io/badge/Interface-PyQt5-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.7+-green?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-red?style=for-the-badge)

## ✨ Features

### 🎯 Core Capabilities
- **Voice Recognition**: Speak naturally to HANU-BAI using advanced speech recognition
- **Text-to-Speech**: Choose from multiple voice options for responses
- **Beautiful GUI**: Modern gradient interface with smooth animations
- **Theme System**: Switch between Fairy Tail, Ocean Breeze, and Sunset Glow themes
- **Smart Responses**: Intelligent AI responses powered by OpenAI GPT

### 🔧 Modules
- **📁 File Explorer**: Browse and manage your files
- **🌐 Web Crawler**: Extract information from websites
- **🐙 GitHub Search**: Search repositories and manage code
- **🎫 Ticket Booking**: Handle event and travel bookings
- **🤖 AI Sync**: Synchronize with various AI services
- **🔧 Error Solver**: Debug and solve coding problems
- **🐍 Python Documentation**: Search Python documentation and get help on Python topics

### 🛡️ Development Features
- **Dev/Prod Toggle**: Test without API keys using mock responses
- **Comprehensive Logging**: Track all interactions and system events
- **Error Handling**: Graceful fallbacks and user-friendly error messages
- **Modular Architecture**: Clean, maintainable code structure

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Microphone (for voice input)
- Speakers/Headphones (for voice output)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd HANU-BAI
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment (Optional)**
   ```bash
   # Copy the sample environment file
   cp .env.example .env
   
   # Edit .env and add your OpenAI API key
   # OPENAI_API_KEY=your_actual_api_key_here
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

## 🎮 Usage

### First Launch
When you first run HANU-BAI, you'll see:
- A beautiful gradient interface
- Welcome message with current mode (DEV/PROD)
- Sidebar with modules
- Input area with voice and text options

### Basic Commands
- `help` - Show available commands
- `exit` - Close the application
- `clear` - Clear the chat history

### Python Documentation Commands
- `python <query>` - Search Python documentation (e.g., `python list comprehension`)
- `help <topic>` - Get help on a specific Python topic (e.g., `help list` or `python_help os.path`)

### Voice Interaction
1. Click the 🎤 microphone button
2. Speak your question or command
3. HANU-BAI will process and respond with both text and voice

### Text Interaction
1. Type your message in the input field
2. Press Enter or click the ▶ send button
3. Get instant responses

### Module Usage
Click any module button in the sidebar to activate specific features:
- Each module provides specialized functionality
- In DEV mode, you'll see mock responses
- In PROD mode, full functionality is available

## ⚙️ Configuration

### Development vs Production Mode

**Development Mode (Default)**
- Set `DEV_MODE = True` in `config.py`
- No API key required
- Mock responses for all AI interactions
- Perfect for testing and development

**Production Mode**
- Set `DEV_MODE = False` in `config.py`
- Requires OpenAI API key in `.env` file
- Full AI capabilities enabled
- Real-time responses from ChatGPT

### Themes
Choose from three beautiful themes:
- **Fairy Tail**: Purple to blue gradient (default)
- **Ocean Breeze**: Blue to teal gradient
- **Sunset Glow**: Orange to red gradient

### Voice Options
- **Girl Soft**: Friendly female voice (default)
- **Male Professional**: Professional male voice
- **Neutral Calm**: Balanced neutral voice

## 📁 Project Structure

```
HANU-BAI/
├── main.py                 # Application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── README.md             # This file
├── core/                 # Core functionality
│   ├── ai_service.py     # AI/OpenAI integration
│   ├── voice_service.py  # Speech recognition & TTS
│   ├── brain.py          # Main engine (legacy)
│   └── ...
├── gui/                  # User interface
│   ├── app_window.py     # Main GUI application
│   └── ...
├── modules/              # Feature modules
│   ├── file_explorer.py
│   ├── web_crawler.py
│   └── ...
├── database/            # Local databases
│   ├── logs.db
│   └── user.db
└── tests/              # Unit tests
    └── ...
```

## 🔧 Development

### Adding New Modules
1. Create a new file in the `modules/` directory
2. Add module configuration to `config.py` MODULES list
3. Implement the module functionality
4. The GUI will automatically include your module

### Customizing Themes
1. Edit the `THEMES` dictionary in `config.py`
2. Add new color schemes with gradient definitions
3. Themes will appear in the dropdown automatically

### API Integration
1. Add your service configuration to `config.py`
2. Implement the service in the appropriate module
3. Handle both DEV and PROD modes appropriately

## 🐛 Troubleshooting

### Voice Recognition Issues
- **No microphone detected**: Check system audio settings
- **Poor recognition**: Ensure quiet environment and clear speech
- **Permission denied**: Grant microphone access to Python/Terminal

### Installation Problems
- **PyQt5 installation fails**: Try `pip install PyQt5-tools`
- **Audio issues**: Install `pip install PyAudio` separately
- **Import errors**: Ensure all dependencies are installed

### API Issues
- **OpenAI errors**: Verify API key in `.env` file
- **Rate limiting**: Check your OpenAI usage limits
- **Network issues**: Ensure stable internet connection

## 📝 Logging

HANU-BAI logs all interactions to `hanu_bai.log`:
- User inputs (voice and text)
- AI responses
- System events
- Error messages
- Module activations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT integration
- PyQt5 for the beautiful GUI framework
- Speech recognition libraries
- The open-source community

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Review the logs in `hanu_bai.log`
3. Open an issue on GitHub
4. Join our community discussions

---

**Made with ❤️ for the AI community**

*HANU-BAI - Where intelligence meets beauty*
