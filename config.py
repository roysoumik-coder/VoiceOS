from pathlib import Path

# Application information
APP_NAME = "VoiceOS"
ASSISTANT_NAME = "Parth"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Intelligent Voice-Controlled PC Operating System"

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Main directories
FRONTEND_DIR = BASE_DIR / "frontend"
BACKEND_DIR = BASE_DIR / "backend"
ASSETS_DIR = BASE_DIR / "assets"
DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"
MODELS_DIR = BASE_DIR / "models"

# Database
DATABASE_PATH = DATABASE_DIR / "voiceos.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Speech recognition
DEFAULT_LANGUAGE = "en-US"
DEFAULT_RECOGNITION_MODE = "online"

# Vosk offline model
VOSK_MODEL_PATH = MODELS_DIR / "vosk-model-small-en-us-0.15"

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1

# Dashboard settings
WINDOW_TITLE = "VoiceOS - Intelligent Voice Assistant"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750

# Logging
LOG_FILE = LOGS_DIR / "voiceos.log"
LOG_LEVEL = "INFO"
