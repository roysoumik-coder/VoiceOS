import sys
import math
from datetime import datetime

from config import ASSISTANT_NAME

from PySide6.QtCore import (
    Qt,
    QTimer,
    QThread,
    Signal,
    QRectF,
    QPointF,
)
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPen,
    QRadialGradient,
    QFont,
)
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QGridLayout,
    QStackedWidget,
    QScrollArea,
)


from backend.monitoring.system_monitor import get_system_info
from backend.speech.microphone import microphone
from backend.speech.speech_to_text import speech_to_text
from backend.commands.command_router import process_command
from backend.response.text_to_speech import speak


# ==========================================================
# PARTH VOICE WORKER
# ==========================================================

class VoiceWorker(QThread):

    status_changed = Signal(str)
    command_recognized = Signal(str)
    response_ready = Signal(str)
    speak_requested = Signal(str)
    error_occurred = Signal(str)

    def __init__(self):
        super().__init__()
        self.running = True

    def stop(self):
        self.running = False

    def run(self):
        try:
            # Time-based greeting
            hour = datetime.now().hour

            if 5 <= hour < 12:
                greeting = "Good morning"
            elif 12 <= hour < 17:
                greeting = "Good afternoon"
            else:
                greeting = "Good evening"

            # Speak greeting through the dashboard's main thread.
            self.speak_requested.emit(
                f"{greeting}! I am {ASSISTANT_NAME}. "
                "Your VoiceOS assistant is ready. "
                "How can I help you today?"
            )

            while self.running:
                self.status_changed.emit("Listening...")

                audio = microphone.listen(
                    timeout=5,
                    phrase_time_limit=8
                )

                if not self.running:
                    break

                if audio is None:
                    self.status_changed.emit(
                        "Waiting for your voice..."
                    )
                    continue

                self.status_changed.emit("Recognizing speech...")

                recognized_text = speech_to_text.recognize(
                    audio,
                    mode="online"
                )

                if not self.running:
                    break

                if not recognized_text:
                    self.status_changed.emit(
                        "Could not understand. Try again."
                    )
                    continue

                self.command_recognized.emit(recognized_text)
                self.status_changed.emit("Processing command...")

                # Process the command without speaking in this worker thread.
                response = process_command(
                    recognized_text,
                    speak_response=False
                )

                self.response_ready.emit(response)

                # This blocking signal waits until the main-thread
                # speech method has finished speaking.
                self.speak_requested.emit(response)

                # Stop only after the goodbye message has been spoken.
                if "goodbye" in response.lower():
                    self.status_changed.emit(
                        "Parth has finished saying goodbye."
                    )
                    break

        except Exception as error:
            self.error_occurred.emit(str(error))

        finally:
            self.status_changed.emit("Voice control stopped.")


# ==========================================================
# ANIMATED JARVIS AI CORE
# ==========================================================

class AICoreWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.angle = 0
        self.state = "idle"

        self.setMinimumSize(250, 250)

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(
            self.animate
        )
        self.animation_timer.start(30)

    def animate(self):

        self.angle = (self.angle + 2) % 360
        self.update()

    def set_state(self, state):

        state = state.lower()

        if "listen" in state:
            self.state = "listening"

        elif "recogniz" in state or "process" in state:
            self.state = "processing"

        elif "speak" in state:
            self.state = "speaking"

        elif "stop" in state:
            self.state = "idle"

        else:
            self.state = "idle"

        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        center_x = self.width() / 2
        center_y = self.height() / 2

        radius = min(
            self.width(),
            self.height()
        ) * 0.34

        center = QPointF(center_x, center_y)

        if self.state == "listening":
            color = QColor("#00E5FF")

        elif self.state == "processing":
            color = QColor("#A78BFA")

        elif self.state == "speaking":
            color = QColor("#38BDF8")

        else:
            color = QColor("#2563EB")

        # Outer glow
        glow = QRadialGradient(
            center,
            radius * 1.8
        )

        glow.setColorAt(
            0,
            QColor(
                color.red(),
                color.green(),
                color.blue(),
                75
            )
        )

        glow.setColorAt(
            1,
            QColor(10, 20, 40, 0)
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)

        painter.drawEllipse(
            center,
            radius * 1.8,
            radius * 1.8
        )

        # Outer rotating ring
        painter.setBrush(Qt.BrushStyle.NoBrush)

        pen = QPen(color, 2)
        pen.setCapStyle(
            Qt.PenCapStyle.RoundCap
        )

        painter.setPen(pen)

        outer_rect = QRectF(
            center_x - radius * 1.35,
            center_y - radius * 1.35,
            radius * 2.7,
            radius * 2.7
        )

        painter.drawArc(
            outer_rect,
            int(self.angle * 16),
            int(250 * 16)
        )

        # Second rotating ring
        pen = QPen(
            QColor("#38BDF8"),
            2
        )

        painter.setPen(pen)

        second_rect = QRectF(
            center_x - radius * 1.15,
            center_y - radius * 1.15,
            radius * 2.3,
            radius * 2.3
        )

        painter.drawArc(
            second_rect,
            int(-self.angle * 16),
            int(200 * 16)
        )

        # Orbiting particles
        painter.setPen(Qt.PenStyle.NoPen)

        for i in range(6):

            particle_angle = math.radians(
                self.angle + i * 60
            )

            particle_x = (
                center_x
                + math.cos(particle_angle)
                * radius * 1.25
            )

            particle_y = (
                center_y
                + math.sin(particle_angle)
                * radius * 1.25
            )

            painter.setBrush(color)

            painter.drawEllipse(
                QPointF(particle_x, particle_y),
                4,
                4
            )

        # Inner glowing core
        core_gradient = QRadialGradient(
            center_x - radius * 0.15,
            center_y - radius * 0.15,
            radius * 1.2
        )

        core_gradient.setColorAt(
            0,
            QColor("#FFFFFF")
        )

        core_gradient.setColorAt(
            0.25,
            color
        )

        core_gradient.setColorAt(
            1,
            QColor("#071A38")
        )

        painter.setBrush(core_gradient)

        painter.setPen(
            QPen(color, 2)
        )

        painter.drawEllipse(
            center,
            radius,
            radius
        )

        # Inner circle
        painter.setBrush(
            QColor(7, 20, 45, 160)
        )

        painter.setPen(
            QPen(
                QColor("#7DD3FC"),
                1
            )
        )

        painter.drawEllipse(
            center,
            radius * 0.72,
            radius * 0.72
        )

        # Core text
        painter.setPen(
            QColor("#FFFFFF")
        )

        font = QFont("Segoe UI", 17)
        font.setBold(True)

        painter.setFont(font)

        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            "P A R T H"
        )

        painter.end()


# ==========================================================
# SYSTEM METRIC CARD
# ==========================================================

class MetricCard(QFrame):

    def __init__(self, title, icon, parent=None):

        super().__init__(parent)

        self.setObjectName("MetricCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        heading = QHBoxLayout()

        icon_label = QLabel(icon)
        icon_label.setObjectName("MetricIcon")

        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")

        heading.addWidget(icon_label)
        heading.addWidget(title_label)
        heading.addStretch()

        self.value_label = QLabel("--")
        self.value_label.setObjectName("MetricValue")

        self.detail_label = QLabel(
            "Waiting for data..."
        )
        self.detail_label.setObjectName("MetricDetail")

        layout.addLayout(heading)
        layout.addWidget(self.value_label)
        layout.addWidget(self.detail_label)


# ==========================================================
# MAIN DASHBOARD
# ==========================================================

class VoiceOSDashboard(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            f"VoiceOS | {ASSISTANT_NAME}"
        )

        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)

        self.voice_worker = None
        self.close_requested = False

        self.create_ui()
        self.apply_styles()

        self.timer = QTimer(self)
        self.timer.timeout.connect(
            self.update_system_info
        )
        self.timer.start(2000)

        self.update_system_info()

        self.add_history(
            f"{ASSISTANT_NAME} initialized successfully."
        )

    # ------------------------------------------------------
    # MAIN UI
    # ------------------------------------------------------

    def create_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(
            20, 25, 20, 25
        )
        sidebar_layout.setSpacing(18)

        logo = QLabel("◈  VOICEOS")
        logo.setObjectName("Logo")

        version = QLabel("INTELLIGENT DESKTOP AI")
        version.setObjectName("SideSubtitle")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(version)
        sidebar_layout.addSpacing(35)

        nav_title = QLabel("MAIN MENU")
        nav_title.setObjectName("SideSubtitle")

        sidebar_layout.addWidget(nav_title)

        self.dashboard_nav = QPushButton(
            "◈   Overview"
        )

        self.activity_nav = QPushButton(
            "▤   Activity History"
        )

        for button in [
            self.dashboard_nav,
            self.activity_nav
        ]:

            button.setObjectName("NavButton")
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            sidebar_layout.addWidget(button)

        self.dashboard_nav.clicked.connect(
            lambda: self.switch_page(
                0,
                self.dashboard_nav
            )
        )

        self.activity_nav.clicked.connect(
            lambda: self.switch_page(
                1,
                self.activity_nav
            )
        )

        sidebar_layout.addStretch()

        assistant_info = QLabel(
            "PARTH AI CORE\n\n"
            "●  ONLINE\n"
            "VoiceOS v1.0.0"
        )

        assistant_info.setObjectName(
            "AssistantInfo"
        )

        sidebar_layout.addWidget(assistant_info)

        root.addWidget(sidebar)

        # Main content
        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(
            30, 22, 30, 25
        )
        content_layout.setSpacing(18)

        # Top bar
        topbar = QHBoxLayout()

        page_title = QLabel("Command Center")
        page_title.setObjectName("PageTitle")

        self.status_label = QLabel(
            "● SYSTEM ONLINE"
        )
        self.status_label.setObjectName("Status")

        topbar.addWidget(page_title)
        topbar.addStretch()
        topbar.addWidget(self.status_label)

        content_layout.addLayout(topbar)

        self.pages = QStackedWidget()

        self.create_dashboard_page()
        self.create_activity_page()

        content_layout.addWidget(self.pages)

        root.addWidget(content, 1)

        self.switch_page(
            0,
            self.dashboard_nav
        )

    # ------------------------------------------------------
    # DASHBOARD PAGE
    # ------------------------------------------------------

    def create_dashboard_page(self):

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("MainScroll")
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(5, 5, 5, 15)
        layout.setSpacing(22)

        # Hero panel
        hero = QFrame()
        hero.setObjectName("HeroPanel")

        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(
            25, 20, 35, 20
        )
        hero_layout.setSpacing(25)

        self.ai_core = AICoreWidget()
        self.ai_core.setFixedSize(300, 300)

        hero_layout.addWidget(
            self.ai_core,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        hero_text = QVBoxLayout()
        hero_text.setSpacing(12)

        welcome = QLabel(
            "INTELLIGENT VOICE ASSISTANT"
        )
        welcome.setObjectName("Eyebrow")

        heading = QLabel(
            f"Hello, I'm {ASSISTANT_NAME}."
        )
        heading.setObjectName("HeroTitle")
        heading.setWordWrap(True)

        description = QLabel(
            "Your personal AI assistant is ready "
            "to control and monitor your computer."
        )
        description.setObjectName("HeroDescription")
        description.setWordWrap(True)

        self.voice_status = QLabel(
            "●  SYSTEM READY"
        )
        self.voice_status.setObjectName(
            "VoiceStatus"
        )

        self.voice_button = QPushButton(
            "▶   ACTIVATE PARTH"
        )
        self.voice_button.setObjectName(
            "PrimaryButton"
        )

        self.voice_button.setMinimumHeight(52)

        self.voice_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.voice_button.clicked.connect(
            self.toggle_listening
        )

        hero_text.addWidget(welcome)
        hero_text.addWidget(heading)
        hero_text.addWidget(description)
        hero_text.addSpacing(8)
        hero_text.addWidget(self.voice_status)
        hero_text.addSpacing(8)
        hero_text.addWidget(self.voice_button)
        hero_text.addStretch()

        hero_layout.addLayout(hero_text, 1)

        layout.addWidget(hero)

        # System monitor
        monitor_heading = QLabel(
            "SYSTEM TELEMETRY"
        )
        monitor_heading.setObjectName(
            "SectionTitle"
        )

        layout.addWidget(monitor_heading)

        metrics = QGridLayout()
        metrics.setSpacing(16)

        self.cpu_card = MetricCard(
            "CPU PERFORMANCE",
            "◉"
        )

        self.ram_card = MetricCard(
            "MEMORY USAGE",
            "▣"
        )

        self.disk_card = MetricCard(
            "DISK STORAGE",
            "▤"
        )

        metrics.addWidget(
            self.cpu_card, 0, 0
        )

        metrics.addWidget(
            self.ram_card, 0, 1
        )

        metrics.addWidget(
            self.disk_card, 0, 2
        )

        layout.addLayout(metrics)

        # Conversation
        conversation_title = QLabel(
            "COMMAND INTERFACE"
        )
        conversation_title.setObjectName(
            "SectionTitle"
        )

        layout.addWidget(conversation_title)

        conversation_frame = QFrame()
        conversation_frame.setObjectName(
            "ConversationPanel"
        )

        conversation_layout = QVBoxLayout(
            conversation_frame
        )

        conversation_layout.setContentsMargins(
            18, 15, 18, 15
        )

        conversation_header = QLabel(
            "PARTH CONVERSATION"
        )
        conversation_header.setObjectName(
            "PanelHeading"
        )

        self.command_input = QTextEdit()

        self.command_input.setReadOnly(True)

        self.command_input.setPlaceholderText(
            "Your conversations with Parth "
            "will appear here..."
        )

        self.command_input.setMinimumHeight(140)
        self.command_input.setMaximumHeight(200)

        conversation_layout.addWidget(
            conversation_header
        )

        conversation_layout.addWidget(
            self.command_input
        )

        layout.addWidget(conversation_frame)

        footer = QLabel(
            "VOICEOS  •  PARTH AI CORE  •  ALL SYSTEMS OPERATIONAL"
        )

        footer.setObjectName("Footer")
        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(footer)

        scroll.setWidget(page)

        self.pages.addWidget(scroll)

    # ------------------------------------------------------
    # ACTIVITY PAGE
    # ------------------------------------------------------

    def create_activity_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(18)

        title = QLabel("Activity History")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "A record of your interactions with Parth."
        )
        subtitle.setObjectName("HeroDescription")

        history_frame = QFrame()
        history_frame.setObjectName(
            "ConversationPanel"
        )

        history_layout = QVBoxLayout(
            history_frame
        )

        history_layout.setContentsMargins(
            20, 20, 20, 20
        )

        history_heading = QLabel(
            "RECENT ACTIVITY"
        )
        history_heading.setObjectName(
            "PanelHeading"
        )

        self.history_box = QTextEdit()
        self.history_box.setReadOnly(True)

        self.history_box.setPlaceholderText(
            "VoiceOS activity will appear here..."
        )

        history_layout.addWidget(
            history_heading
        )

        history_layout.addWidget(
            self.history_box
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(history_frame, 1)

        self.pages.addWidget(page)

    # ------------------------------------------------------
    # PAGE NAVIGATION
    # ------------------------------------------------------

    def switch_page(self, index, active_button):

        self.pages.setCurrentIndex(index)

        for button in [
            self.dashboard_nav,
            self.activity_nav
        ]:

            button.setProperty(
                "active",
                button == active_button
            )

            button.style().unpolish(button)
            button.style().polish(button)

    # ------------------------------------------------------
    # SYSTEM MONITORING
    # ------------------------------------------------------

    def update_system_info(self):

        try:

            info = get_system_info()

            self.cpu_card.value_label.setText(
                f"{info['cpu_percent']:.1f}%"
            )

            self.cpu_card.detail_label.setText(
                "Processor utilization"
            )

            self.ram_card.value_label.setText(
                f"{info['ram_percent']:.1f}%"
            )

            self.ram_card.detail_label.setText(
                f"{info['ram_used_gb']:.2f} GB / "
                f"{info['ram_total_gb']:.2f} GB"
            )

            self.disk_card.value_label.setText(
                f"{info['disk_percent']:.1f}%"
            )

            self.disk_card.detail_label.setText(
                f"{info['disk_used_gb']:.2f} GB / "
                f"{info['disk_total_gb']:.2f} GB"
            )

        except Exception as error:

            self.status_label.setText(
                "● MONITOR ERROR"
            )

            self.add_history(
                f"Monitoring error: {error}"
            )

    # ------------------------------------------------------
    # VOICE CONTROL
    # ------------------------------------------------------

    def toggle_listening(self):

        if (
            self.voice_worker is not None
            and self.voice_worker.isRunning()
        ):

            self.voice_worker.stop()

            self.voice_button.setText(
                "STOPPING..."
            )

            self.voice_button.setEnabled(False)

            self.voice_status.setText(
                "● STOPPING PARTH"
            )

            return

        self.voice_worker = VoiceWorker()

        self.voice_worker.status_changed.connect(
            self.update_voice_status
        )

        self.voice_worker.command_recognized.connect(
            self.show_recognized_command
        )

        self.voice_worker.response_ready.connect(
            self.show_parth_response
        )

        self.voice_worker.speak_requested.connect(
            self.speak_response,
            Qt.ConnectionType.BlockingQueuedConnection
        )

        self.voice_worker.error_occurred.connect(
            self.show_voice_error
        )

        self.voice_worker.finished.connect(
            self.on_voice_finished
        )

        self.voice_button.setText(
            "■   STOP PARTH"
        )

        self.voice_button.setEnabled(True)

        self.status_label.setText(
            "● PARTH ACTIVE"
        )

        self.add_history(
            f"{ASSISTANT_NAME} voice control started."
        )

        self.voice_worker.start()

    def update_voice_status(self, message):

        self.voice_status.setText(
            f"●  {message.upper()}"
        )

        self.ai_core.set_state(message)

        if "listen" in message.lower():
            self.status_label.setText(
                "● LISTENING"
            )

        elif "recogniz" in message.lower():
            self.status_label.setText(
                "● RECOGNIZING"
            )

        elif "process" in message.lower():
            self.status_label.setText(
                "● PROCESSING"
            )

    def show_recognized_command(self, command):

        self.command_input.append(
            f"YOU  ›  {command}"
        )

        self.add_history(
            f"Recognized command: {command}"
        )

    def speak_response(self, text):
        def speak_response(self, text):
           self.ai_core.set_state("speaking")
        speak(text)

    def show_parth_response(self, response): 

        self.command_input.append(
            f"PARTH  ›  {response}"
        )

        self.add_history(
            f"{ASSISTANT_NAME}: {response}"
        )

    def show_voice_error(self, error):

        self.add_history(
            f"Voice error: {error}"
        )

        self.voice_status.setText(
            "● VOICE ERROR" 
        )

    def on_voice_finished(self):

        self.voice_button.setText(
            "▶   ACTIVATE PARTH"
        )

        self.voice_button.setEnabled(True)

        self.voice_status.setText(
            "● SYSTEM READY"
        )

        self.status_label.setText(
            "● SYSTEM ONLINE"
        )

        self.ai_core.set_state("idle")

        self.add_history(
            f"{ASSISTANT_NAME} voice control stopped."
        )

        if self.close_requested:
            QTimer.singleShot(0, self.close)

    # ------------------------------------------------------
    # COMMAND HISTORY
    # ------------------------------------------------------

    def add_history(self, message):

        timestamp = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.history_box.append(
            f"[{timestamp}]  {message}"
        )

    # ------------------------------------------------------
    # FUTURISTIC STYLING
    # ------------------------------------------------------

    def apply_styles(self):

        self.setStyleSheet("""

            QMainWindow {
                background-color: #050B18;
            }

            QWidget {
                color: #E2E8F0;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#Sidebar {
                background-color: #080F20;
                border-right: 1px solid #172B45;
            }

            QLabel#Logo {
                font-size: 22px;
                font-weight: bold;
                color: #38BDF8;
            }

            QLabel#SideSubtitle {
                color: #64748B;
                font-size: 9px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QPushButton#NavButton {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                text-align: left;
                padding: 14px;
                border-radius: 9px;
                font-weight: bold;
            }

            QPushButton#NavButton:hover {
                background-color: #13243A;
                color: #38BDF8;
            }

            QPushButton#NavButton[active="true"] {
                background-color: #102D48;
                color: #38BDF8;
                border-left: 3px solid #22D3EE;
            }

            QLabel#AssistantInfo {
                background-color: #101E32;
                border: 1px solid #1D3855;
                border-radius: 10px;
                padding: 15px;
                color: #38BDF8;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#PageTitle {
                color: #F8FAFC;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#Status {
                color: #22D3EE;
                font-size: 11px;
                font-weight: bold;
            }

            QFrame#HeroPanel {
                background-color: #0B172B;
                border: 1px solid #164E70;
                border-radius: 18px;
            }

            QLabel#Eyebrow {
                color: #22D3EE;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QLabel#HeroTitle {
                color: #F8FAFC;
                font-size: 31px;
                font-weight: bold;
            }

            QLabel#HeroDescription {
                color: #94A3B8;
                font-size: 13px;
            }

            QLabel#VoiceStatus {
                color: #38BDF8;
                font-weight: bold;
                font-size: 12px;
            }

            QPushButton#PrimaryButton {
                background-color: #087EAD;
                color: white;
                border: 1px solid #38BDF8;
                border-radius: 10px;
                padding: 15px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QPushButton#PrimaryButton:hover {
                background-color: #0891B2;
            }

            QPushButton#PrimaryButton:disabled {
                background-color: #263B50;
                color: #94A3B8;
            }

            QLabel#SectionTitle {
                color: #67E8F9;
                font-size: 13px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QFrame#MetricCard {
                background-color: #0D192B;
                border: 1px solid #1E3A55;
                border-radius: 13px;
            }

            QLabel#MetricIcon {
                color: #22D3EE;
                font-size: 19px;
            }

            QLabel#MetricTitle {
                color: #94A3B8;
                font-size: 10px;
                font-weight: bold;
            }

            QLabel#MetricValue {
                color: #38BDF8;
                font-size: 29px;
                font-weight: bold;
            }

            QLabel#MetricDetail {
                color: #64748B;
                font-size: 11px;
            }

            QFrame#ConversationPanel {
                background-color: #0B172B;
                border: 1px solid #1E3A55;
                border-radius: 13px;
            }

            QLabel#PanelHeading {
                color: #67E8F9;
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QTextEdit {
                background-color: #07111F;
                color: #BAE6FD;
                border: 1px solid #18334E;
                border-radius: 9px;
                padding: 12px;
                selection-background-color: #075985;
            }

            QScrollArea {
                border: none;
                background-color: transparent;
            }

            QLabel#Footer {
                color: #475569;
                font-size: 9px;
                letter-spacing: 2px;
            }

        """)

    # ------------------------------------------------------
    # SAFE APPLICATION EXIT
    # ------------------------------------------------------

    def closeEvent(self, event):

        if (
            self.voice_worker is not None
            and self.voice_worker.isRunning()
        ):

            self.close_requested = True

            self.voice_worker.stop()

            self.voice_button.setEnabled(False)

            self.voice_button.setText(
                "STOPPING..."
            )

            self.voice_status.setText(
                "● STOPPING BEFORE EXIT"
            )

            event.ignore()
            return

        event.accept()


# ==========================================================
# RUN APPLICATION
# ==========================================================

def run_dashboard():

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    window = VoiceOSDashboard()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(run_dashboard())
