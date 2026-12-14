
# Nexus AI — Intelligence, Reimagined

A local AI-powered desktop assistant built using
Python, Ollama and Llama 3.2.

## Features

- Local conversational AI
- Real-time response streaming
- Persistent conversation history
- Search, rename and delete conversations
- Temporary chat mode
- Conversation export
- Premium dark-themed interface
- Automatic Ollama startup launcher
- Windows executable launcher

## Technology Stack

Python | Streamlit | Ollama | Llama 3.2 |
SQLite | PyWebView | PyInstaller | HTML | CSS

## Installation

1. Install Python and Ollama.
2. Create a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Download the model:

   ollama pull llama3.2:1b

5. Ensure Ollama is running.
6. Launch the application:

   python desktop.py

## Privacy

AI inference runs locally.
Conversation history is stored in SQLite.
Database encryption is not yet implemented.

## Current Limitations

The executable is a launcher, not a standalone
application. Some launcher paths require configuration.

## Future Enhancements

- PDF and document analysis
- Voice assistant integration
- Multiple AI models
- Database encryption
- Online demo deployment
