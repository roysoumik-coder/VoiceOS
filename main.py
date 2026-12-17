import sys

from PySide6.QtWidgets import QApplication

from config import APP_NAME, APP_VERSION
from frontend.dashboard import VoiceOSDashboard

def main():
    print(f"Starting {APP_NAME} v{APP_VERSION}...")

    app = QApplication(sys.argv)

    window = VoiceOSDashboard()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

