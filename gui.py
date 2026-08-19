import sys
import os
import math
import random
import time
import psutil
import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QRadialGradient, QLinearGradient
)

from listener import Listener
from speaker import Speaker
from ai import AI
from commands import CommandHandler
import config


# ==============================================================================
# 1. ARC REACTOR WIDGET (Sci-Fi Holographic Central Visualizer)
# ==============================================================================
class ArcReactorWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 280)
        self.angle = 0.0
        self.pulse = 0.0
        self.pulse_dir = 0.05
        self.status = "IDLE"  # IDLE, LISTENING, THINKING, SPEAKING
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)  # ~60 FPS

    def set_status(self, status):
        self.status = status
        self.update()

    def update_animation(self):
        if self.status == "THINKING":
            self.angle += 4.0
        elif self.status == "LISTENING":
            self.angle += 2.5
        elif self.status == "SPEAKING":
            self.angle += 3.0
        else:
            self.angle += 0.8

        if self.angle >= 360.0:
            self.angle -= 360.0

        self.pulse += self.pulse_dir
        if self.pulse >= 1.0 or self.pulse <= 0.0:
            self.pulse_dir *= -1.0

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        center = QPointF(width / 2.0, height / 2.0)
        radius = min(width, height) / 2.2

        if self.status == "LISTENING":
            c_main = QColor(0, 240, 255)
            c_glow = QColor(0, 180, 255, 120)
            c_accent = QColor(0, 255, 170)
        elif self.status == "THINKING":
            c_main = QColor(180, 80, 255)
            c_glow = QColor(140, 0, 255, 120)
            c_accent = QColor(255, 0, 200)
        elif self.status == "SPEAKING":
            c_main = QColor(255, 185, 0)
            c_glow = QColor(255, 140, 0, 120)
            c_accent = QColor(255, 230, 100)
        else:  # IDLE
            c_main = QColor(0, 210, 255)
            c_glow = QColor(0, 120, 210, 80)
            c_accent = QColor(0, 160, 230)

        # Background Glow
        radial = QRadialGradient(center, radius * 1.3)
        radial.setColorAt(0.0, QColor(c_glow.red(), c_glow.green(), c_glow.blue(), int(60 + 40 * self.pulse)))
        radial.setColorAt(0.7, QColor(c_glow.red(), c_glow.green(), c_glow.blue(), 15))
        radial.setColorAt(1.0, QColor(10, 15, 29, 0))
        painter.setBrush(QBrush(radial))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius * 1.3, radius * 1.3)

        # Tech Ring
        pen_outer = QPen(c_main, 2)
        pen_outer.setDashPattern([4, 6])
        painter.setPen(pen_outer)
        painter.drawEllipse(center, radius * 0.95, radius * 0.95)

        # Rotating Outer Segmented Ring
        painter.save()
        painter.translate(center)
        painter.rotate(self.angle)

        num_segments = 12
        seg_angle = 360.0 / num_segments
        pen_seg = QPen(c_main, 3)
        painter.setPen(pen_seg)

        for i in range(num_segments):
            if i % 2 == 0:
                painter.drawArc(
                    QRectF(-radius * 0.85, -radius * 0.85, radius * 1.7, radius * 1.7),
                    int(i * seg_angle * 16),
                    int((seg_angle - 8) * 16)
                )

        # Counter-rotating Inner Ring
        painter.rotate(-self.angle * 2.2)
        pen_inner = QPen(c_accent, 2)
        painter.setPen(pen_inner)
        for i in range(8):
            painter.drawArc(
                QRectF(-radius * 0.65, -radius * 0.65, radius * 1.3, radius * 1.3),
                int(i * 45 * 16),
                int(22 * 16)
            )

        # Tri-Nodes
        for i in range(3):
            painter.rotate(120)
            node_grad = QRadialGradient(QPointF(0, -radius * 0.45), radius * 0.15)
            node_grad.setColorAt(0.0, c_accent)
            node_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.setBrush(QBrush(node_grad))
            painter.setPen(QPen(c_main, 1.5))
            painter.drawEllipse(QPointF(0, -radius * 0.45), radius * 0.1, radius * 0.1)

        painter.restore()

        # Core Pulsing Heart
        core_radius = radius * (0.35 + 0.05 * math.sin(self.pulse * math.pi))
        core_grad = QRadialGradient(center, core_radius)
        core_grad.setColorAt(0.0, QColor(255, 255, 255, 240))
        core_grad.setColorAt(0.4, c_main)
        core_grad.setColorAt(0.8, c_glow)
        core_grad.setColorAt(1.0, QColor(10, 15, 29, 0))

        painter.setBrush(QBrush(core_grad))
        painter.setPen(QPen(c_main, 2))
        painter.drawEllipse(center, core_radius, core_radius)

        # Status Label Text inside Center
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(255, 255, 255, 220)))
        painter.drawText(
            QRectF(center.x() - radius, center.y() - 12, radius * 2, 24),
            Qt.AlignmentFlag.AlignCenter,
            self.status
        )


# ==============================================================================
# 2. WAVEFORM AUDIO VISUALIZER WIDGET
# ==============================================================================
class WaveformWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(50)
        self.bars = [10] * 32
        self.status = "IDLE"
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate_waveform)
        self.timer.start(50)

    def set_status(self, status):
        self.status = status

    def animate_waveform(self):
        for i in range(len(self.bars)):
            if self.status == "LISTENING":
                self.bars[i] = random.randint(15, 45)
            elif self.status == "SPEAKING":
                self.bars[i] = random.randint(20, 48)
            elif self.status == "THINKING":
                self.bars[i] = int(25 + 15 * math.sin(time.time() * 5 + i * 0.3))
            else:
                self.bars[i] = random.randint(4, 12)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        bar_count = len(self.bars)
        spacing = 4
        bar_width = max(2, (width - (bar_count * spacing)) // bar_count)

        if self.status == "LISTENING":
            color = QColor(0, 240, 255)
        elif self.status == "SPEAKING":
            color = QColor(255, 185, 0)
        elif self.status == "THINKING":
            color = QColor(180, 80, 255)
        else:
            color = QColor(0, 180, 230, 100)

        for i in range(bar_count):
            h = self.bars[i]
            x = i * (bar_width + spacing) + (width - (bar_count * (bar_width + spacing))) // 2
            y = (height - h) // 2

            grad = QLinearGradient(x, y, x, y + h)
            grad.setColorAt(0.0, color)
            grad.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 50))

            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(x, y, bar_width, h, 2, 2)


# ==============================================================================
# 3. ROBUST WORKER THREADS
# ==============================================================================
class CommandWorker(QThread):
    finished_signal = pyqtSignal(str, str)  # raw_cmd, response
    error_signal = pyqtSignal(str)

    def __init__(self, command_text, commands_handler, ai_brain):
        super().__init__()
        self.command_text = command_text
        self.commands_handler = commands_handler
        self.ai_brain = ai_brain

    def run(self):
        try:
            text = self.command_text.strip()
            if text.lower().startswith("jarvis "):
                text = text[7:].strip()
            elif text.lower() == "jarvis":
                text = ""

            if not text:
                self.finished_signal.emit(self.command_text, "Yes Sir?")
                return

            handled, response = self.commands_handler.execute(text)
            if not handled:
                response = self.ai_brain.ask(text)

            self.finished_signal.emit(self.command_text, str(response))
        except Exception as e:
            self.error_signal.emit(str(e))


class SpeechWorker(QThread):
    finished_signal = pyqtSignal()
    error_signal = pyqtSignal(str)

    def __init__(self, speaker, text):
        super().__init__()
        self.speaker = speaker
        self.text = text

    def run(self):
        try:
            self.speaker.speak(self.text)
        except Exception as e:
            self.error_signal.emit(str(e))
        finally:
            self.finished_signal.emit()


class VoiceListenerWorker(QThread):
    voice_detected = pyqtSignal(str)
    status_changed = pyqtSignal(str)

    def __init__(self, listener):
        super().__init__()
        self.listener = listener
        self.is_running = True

    def stop(self):
        self.is_running = False

    def run(self):
        while self.is_running:
            try:
                self.status_changed.emit("LISTENING")
                text = self.listener.listen()
                if text and self.is_running:
                    self.voice_detected.emit(text)
            except Exception as e:
                print("VoiceListenerWorker Exception:", e)
            time.sleep(0.1)


# ==============================================================================
# 4. MAIN JARVIS WINDOW (STUNNING SCI-FI INTERFACE)
# ==============================================================================
class JarvisGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S — Artificial Intelligence System 2.0")
        self.resize(1100, 720)
        self.setMinimumSize(900, 600)

        # Backend Components
        self.commands = CommandHandler()
        self.listener = Listener()
        self.speaker = Speaker()
        self.brain = AI()

        self.is_mic_active = True
        self.command_worker = None
        self.speech_worker = None

        # Apply Global Dark Sci-Fi StyleSheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #070a12;
            }
            QWidget {
                color: #e0f2fe;
                font-family: 'Segoe UI', 'Consolas', sans-serif;
            }
            QFrame#Panel {
                background-color: rgba(13, 22, 40, 0.75);
                border: 1px solid rgba(0, 240, 255, 0.25);
                border-radius: 12px;
            }
            QLabel {
                font-size: 13px;
            }
            QLabel#Title {
                font-size: 20px;
                font-weight: bold;
                color: #00f0ff;
                letter-spacing: 2px;
            }
            QLabel#SubTitle {
                font-size: 11px;
                color: #0088aa;
                letter-spacing: 1px;
            }
            QTextEdit#Console {
                background-color: rgba(6, 11, 22, 0.9);
                border: 1px solid rgba(0, 240, 255, 0.2);
                border-radius: 8px;
                color: #00f0ff;
                font-family: 'Consolas', monospace;
                font-size: 13px;
                padding: 10px;
            }
            QLineEdit#InputBar {
                background-color: rgba(10, 20, 38, 0.9);
                border: 1px solid #00f0ff;
                border-radius: 20px;
                color: #ffffff;
                font-size: 14px;
                padding: 8px 16px;
                selection-background-color: #00f0ff;
                selection-color: #000000;
            }
            QLineEdit#InputBar:focus {
                border: 2px solid #00f0ff;
                background-color: rgba(15, 30, 55, 0.95);
            }
            QPushButton#ActionBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(0, 240, 255, 0.15), stop:1 rgba(0, 150, 255, 0.3));
                border: 1px solid #00f0ff;
                border-radius: 18px;
                color: #00f0ff;
                font-size: 13px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton#ActionBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(0, 240, 255, 0.4), stop:1 rgba(0, 180, 255, 0.6));
                color: #ffffff;
                border: 1px solid #ffffff;
            }
            QPushButton#ActionBtn:pressed {
                background: #00f0ff;
                color: #000000;
            }
            QPushButton#MicBtnActive {
                background-color: rgba(0, 255, 170, 0.2);
                border: 1px solid #00ffaa;
                border-radius: 18px;
                color: #00ffaa;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton#MicBtnActive:hover {
                background-color: rgba(0, 255, 170, 0.4);
                color: #ffffff;
            }
            QPushButton#MicBtnMuted {
                background-color: rgba(255, 50, 80, 0.2);
                border: 1px solid #ff3250;
                border-radius: 18px;
                color: #ff3250;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton#QuickBtn {
                background-color: rgba(0, 180, 255, 0.08);
                border: 1px solid rgba(0, 240, 255, 0.25);
                border-radius: 8px;
                color: #88d0ff;
                font-size: 12px;
                padding: 6px 12px;
            }
            QPushButton#QuickBtn:hover {
                background-color: rgba(0, 240, 255, 0.25);
                color: #ffffff;
                border: 1px solid #00f0ff;
            }
            QProgressBar {
                background-color: rgba(10, 20, 35, 0.8);
                border: 1px solid rgba(0, 240, 255, 0.3);
                border-radius: 4px;
                text-align: center;
                color: #00f0ff;
                font-size: 10px;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0088ff, stop:1 #00f0ff);
                border-radius: 3px;
            }
        """)

        self.init_ui()
        self.start_telemetry_timer()
        self.start_voice_listener()

        # Welcome greeting
        self.append_console("JARVIS", "Hello Sir, J.A.R.V.I.S is online and ready for your command.")
        self.speak_text("Hello Sir, J.A.R.V.I.S is online and ready for your command.")

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)

        # HEADER BAR
        header_frame = QFrame()
        header_frame.setObjectName("Panel")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 10, 16, 10)

        title_box = QVBoxLayout()
        title_lbl = QLabel("J.A.R.V.I.S 2.0")
        title_lbl.setObjectName("Title")
        subtitle_lbl = QLabel("JUST A RATHER VERY INTELLIGENT SYSTEM — SYSTEM ONLINE")
        subtitle_lbl.setObjectName("SubTitle")
        title_box.addWidget(title_lbl)
        title_box.addWidget(subtitle_lbl)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        # Telemetry
        self.cpu_lbl = QLabel("CPU: 0%")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setFixedSize(90, 12)

        self.ram_lbl = QLabel("RAM: 0%")
        self.ram_bar = QProgressBar()
        self.ram_bar.setFixedSize(90, 12)

        self.clock_lbl = QLabel("00:00:00")
        self.clock_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #00f0ff; font-family: 'Consolas';")

        telemetry_layout = QHBoxLayout()
        telemetry_layout.setSpacing(12)

        cpu_box = QVBoxLayout()
        cpu_box.addWidget(self.cpu_lbl)
        cpu_box.addWidget(self.cpu_bar)

        ram_box = QVBoxLayout()
        ram_box.addWidget(self.ram_lbl)
        ram_box.addWidget(self.ram_bar)

        telemetry_layout.addLayout(cpu_box)
        telemetry_layout.addLayout(ram_box)
        telemetry_layout.addWidget(self.clock_lbl)

        header_layout.addLayout(telemetry_layout)
        main_layout.addWidget(header_frame)

        # BODY SECTION
        body_layout = QHBoxLayout()
        body_layout.setSpacing(14)

        # LEFT PANEL: VISUALIZER
        left_panel = QFrame()
        left_panel.setObjectName("Panel")
        left_panel.setFixedWidth(360)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(10)

        left_title = QLabel("SYSTEM CORE VISUALIZER")
        left_title.setStyleSheet("color: #0088aa; font-weight: bold; font-size: 11px; letter-spacing: 1px;")
        left_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(left_title)

        self.arc_reactor = ArcReactorWidget()
        left_layout.addWidget(self.arc_reactor, alignment=Qt.AlignmentFlag.AlignCenter)

        self.status_lbl = QLabel("SYSTEM STATUS: ONLINE")
        self.status_lbl.setStyleSheet("color: #00f0ff; font-weight: bold; font-size: 12px; font-family: 'Consolas';")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.status_lbl)

        self.waveform = WaveformWidget()
        left_layout.addWidget(self.waveform)

        # Quick Commands
        quick_lbl = QLabel("QUICK COMMANDS")
        quick_lbl.setStyleSheet("color: #0088aa; font-weight: bold; font-size: 11px; margin-top: 6px;")
        left_layout.addWidget(quick_lbl)

        quick_grid = QHBoxLayout()
        quick_grid.setSpacing(6)

        btn_yt = QPushButton("YouTube")
        btn_yt.setObjectName("QuickBtn")
        btn_yt.clicked.connect(lambda: self.process_command("open youtube"))

        btn_gpt = QPushButton("ChatGPT")
        btn_gpt.setObjectName("QuickBtn")
        btn_gpt.clicked.connect(lambda: self.process_command("open chatgpt"))

        btn_time = QPushButton("Time")
        btn_time.setObjectName("QuickBtn")
        btn_time.clicked.connect(lambda: self.process_command("time"))

        btn_shot = QPushButton("Screenshot")
        btn_shot.setObjectName("QuickBtn")
        btn_shot.clicked.connect(lambda: self.process_command("screenshot"))

        quick_grid.addWidget(btn_yt)
        quick_grid.addWidget(btn_gpt)
        quick_grid.addWidget(btn_time)
        quick_grid.addWidget(btn_shot)
        left_layout.addLayout(quick_grid)

        body_layout.addWidget(left_panel)

        # RIGHT PANEL: CONSOLE TERMINAL & INPUT BAR
        right_panel = QFrame()
        right_panel.setObjectName("Panel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(10)

        right_title = QLabel("COMMUNICATIONS TERMINAL LOG")
        right_title.setStyleSheet("color: #0088aa; font-weight: bold; font-size: 11px; letter-spacing: 1px;")
        right_layout.addWidget(right_title)

        self.console = QTextEdit()
        self.console.setObjectName("Console")
        self.console.setReadOnly(True)
        right_layout.addWidget(self.console)

        # INPUT BAR SECTION
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.input_bar = QLineEdit()
        self.input_bar.setObjectName("InputBar")
        self.input_bar.setPlaceholderText("Type a command or message here and press Enter...")
        self.input_bar.returnPressed.connect(self.on_send_clicked)
        input_layout.addWidget(self.input_bar)

        send_btn = QPushButton("SEND")
        send_btn.setObjectName("ActionBtn")
        send_btn.clicked.connect(self.on_send_clicked)
        input_layout.addWidget(send_btn)

        self.mic_btn = QPushButton("MIC: ACTIVE")
        self.mic_btn.setObjectName("MicBtnActive")
        self.mic_btn.clicked.connect(self.toggle_mic)
        input_layout.addWidget(self.mic_btn)

        right_layout.addLayout(input_layout)
        body_layout.addWidget(right_panel)

        main_layout.addLayout(body_layout)

    # TELEMETRY
    def start_telemetry_timer(self):
        self.telemetry_timer = QTimer(self)
        self.telemetry_timer.timeout.connect(self.update_telemetry)
        self.telemetry_timer.start(1000)
        self.update_telemetry()

    def update_telemetry(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        now = datetime.datetime.now().strftime("%H:%M:%S")

        self.cpu_lbl.setText(f"CPU: {cpu}%")
        self.cpu_bar.setValue(int(cpu))

        self.ram_lbl.setText(f"RAM: {ram}%")
        self.ram_bar.setValue(int(ram))

        self.clock_lbl.setText(now)

    # VOICE LISTENER
    def start_voice_listener(self):
        self.listener_worker = VoiceListenerWorker(self.listener)
        self.listener_worker.voice_detected.connect(self.on_voice_detected)
        self.listener_worker.status_changed.connect(self.on_listener_status)
        self.listener_worker.start()

    def toggle_mic(self):
        self.is_mic_active = not self.is_mic_active
        if self.is_mic_active:
            self.mic_btn.setText("MIC: ACTIVE")
            self.mic_btn.setObjectName("MicBtnActive")
            self.listener_worker.is_running = True
            if not self.listener_worker.isRunning():
                self.listener_worker.start()
            self.append_console("SYSTEM", "Microphone activated.")
        else:
            self.mic_btn.setText("MIC: MUTED")
            self.mic_btn.setObjectName("MicBtnMuted")
            self.listener_worker.is_running = False
            self.append_console("SYSTEM", "Microphone muted.")
            self.update_ui_state("IDLE", "SYSTEM READY")

        self.mic_btn.setStyle(self.mic_btn.style())

    def on_listener_status(self, status):
        if self.is_mic_active and (self.command_worker is None or not self.command_worker.isRunning()) and (self.speech_worker is None or not self.speech_worker.isRunning()):
            self.update_ui_state("LISTENING", "LISTENING FOR VOICE COMMAND...")

    def on_voice_detected(self, text):
        if not text or not self.is_mic_active:
            return

        if "jarvis stop" in text or text.strip() == "stop":
            self.speaker.stop()
            self.append_console("SYSTEM", "Speech stopped.")
            self.update_ui_state("IDLE", "SPEECH STOPPED")
            return

        if "exit" in text:
            self.append_console("JARVIS", "Goodbye Sir.")
            self.speak_text("Goodbye Sir.")
            QTimer.singleShot(2000, self.close)
            return

        if text.strip() == "jarvis":
            self.append_console("USER", text)
            self.append_console("JARVIS", "Yes Sir?")
            self.speak_text("Yes Sir?")
            return

        if text.startswith("jarvis "):
            self.process_command(text)

    # TEXT MESSAGE & COMMAND PROCESSING
    def on_send_clicked(self):
        text = self.input_bar.text().strip()
        if not text:
            return

        self.input_bar.clear()
        self.input_bar.setFocus()
        self.speaker.stop()  # Stop any previous playing speech
        self.process_command(text)

    def process_command(self, raw_command):
        # Format display text cleanly
        user_display = raw_command
        if user_display.lower().startswith("jarvis "):
            user_display = user_display[7:].strip()

        self.append_console("USER", user_display if user_display else raw_command)

        if "exit" in raw_command.lower():
            self.append_console("JARVIS", "Goodbye Sir.")
            self.speak_text("Goodbye Sir.")
            QTimer.singleShot(2000, self.close)
            return

        self.update_ui_state("THINKING", "PROCESSING COMMAND...")

        # Safe Thread Launching
        if self.command_worker and self.command_worker.isRunning():
            self.command_worker.terminate()

        self.command_worker = CommandWorker(raw_command, self.commands, self.brain)
        self.command_worker.finished_signal.connect(self.on_command_finished)
        self.command_worker.error_signal.connect(self.on_worker_error)
        self.command_worker.start()

    def on_command_finished(self, raw_cmd, response):
        self.append_console("JARVIS", response)
        self.speak_text(response)

    def on_worker_error(self, err_msg):
        self.append_console("SYSTEM", f"Processing error: {err_msg}")
        self.update_ui_state("IDLE", "SYSTEM READY")

    def speak_text(self, text):
        self.update_ui_state("SPEAKING", "JARVIS SPEAKING...")
        
        if self.speech_worker and self.speech_worker.isRunning():
            self.speech_worker.terminate()

        self.speech_worker = SpeechWorker(self.speaker, text)
        self.speech_worker.finished_signal.connect(self.on_speech_finished)
        self.speech_worker.error_signal.connect(self.on_worker_error)
        self.speech_worker.start()

    def on_speech_finished(self):
        self.update_ui_state("IDLE", "SYSTEM READY")

    def update_ui_state(self, state, status_text):
        self.arc_reactor.set_status(state)
        self.waveform.set_status(state)
        self.status_lbl.setText(f"STATUS: {status_text}")

    def append_console(self, sender, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")

        if sender == "USER":
            color = "#00ffaa"
            prefix = "► USER"
        elif sender == "JARVIS":
            color = "#00f0ff"
            prefix = "⚡ JARVIS"
        else:
            color = "#ffb700"
            prefix = "⚙ SYSTEM"

        formatted_html = f"""
            <div style="margin-bottom: 8px;">
                <span style="color: #447799; font-size: 10px;">[{timestamp}]</span>
                <span style="color: {color}; font-weight: bold;"> {prefix}:</span>
                <span style="color: #e0f2fe;"> {message}</span>
            </div>
        """
        self.console.append(formatted_html)
        self.console.verticalScrollBar().setValue(self.console.verticalScrollBar().maximum())

    def closeEvent(self, event):
        if hasattr(self, 'listener_worker') and self.listener_worker.isRunning():
            self.listener_worker.stop()
            self.listener_worker.wait(1000)
        event.accept()


# ==============================================================================
# MAIN LAUNCHER
# ==============================================================================
def main():
    app = QApplication(sys.argv)
    gui = JarvisGUI()
    gui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
