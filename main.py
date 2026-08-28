
import sys, os, json, subprocess
import ctypes
from pathlib import Path
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor, QPainter, QLinearGradient, QIcon
from PySide6.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QFileDialog, QVBoxLayout, QHBoxLayout, QFrame, QGraphicsDropShadowEffect

myappid = "mashud.ahk.neonlauncher.1"
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

APP_DIR = Path(__file__).resolve().parent
def resource_path(relative_path):
    """Mencari file saat dijalankan sebagai Python atau EXE PyInstaller."""
    
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)

    return os.path.join(os.path.abspath("."), relative_path)
CONFIG = APP_DIR / "config.json"

STYLE = """
QWidget { color: #eef3ff; font-family: Segoe UI; }
QPushButton {
 background: rgba(255,255,255,18); border: 1px solid rgba(255,255,255,35);
 border-radius: 14px; padding: 12px 18px; font-size: 14px; font-weight: 600;
}
QPushButton:hover { background: rgba(255,255,255,35); border: 1px solid rgba(120,180,255,130); }
QPushButton#start { background: rgba(55,170,110,150); }
QPushButton#stop { background: rgba(210,70,85,150); }
QLabel#title { font-size: 30px; font-weight: 800; }
QLabel#status { font-size: 13px; padding: 9px 14px; border-radius: 12px; background: rgba(255,255,255,14); }
"""

if sys.platform == "win32":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
        "mashud.ahk.neonlauncher"
    )

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.proc = None
        self.script = self.load_script()
        self.setWindowTitle("Huda-Launcher-System_AHK")
        icon_path = os.path.join(APP_DIR, "icon.ico")
        self.setWindowIcon(QIcon(resource_path("icon.ico"))

        )
        self.resize(720, 460)
        self.setMinimumSize(620, 400)
        self.setStyleSheet(STYLE)
        self.build()

    def paintEvent(self, e):
        p = QPainter(self)
        g = QLinearGradient(0, 0, self.width(), self.height())
        g.setColorAt(0, QColor("#080d1c"))
        g.setColorAt(.5, QColor("#101b36"))
        g.setColorAt(1, QColor("#090b16"))
        p.fillRect(self.rect(), g)

    def glow(self, widget, blur=30):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(blur)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(50, 120, 255, 100))
        widget.setGraphicsEffect(shadow)

    def build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(42, 36, 42, 36)
        layout.setSpacing(18)

        title = QLabel("Huda Launcher System BY AHK")
        title.setObjectName("title")
        subtitle = QLabel("Modern AutoHotkey v2 script controller")
        subtitle.setStyleSheet("color: rgba(235,240,255,150); font-size: 14px;")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        card = QFrame()
        card.setStyleSheet("QFrame { background: rgba(255,255,255,10); border: 1px solid rgba(255,255,255,25); border-radius: 22px; }")
        self.glow(card)
        c = QVBoxLayout(card)
        c.setContentsMargins(24, 24, 24, 24)
        c.setSpacing(15)

        self.path_label = QLabel()
        self.path_label.setWordWrap(True)
        self.path_label.setStyleSheet("color: rgba(235,240,255,180);")
        self.refresh_path()

        self.status = QLabel("● READY")
        self.status.setObjectName("status")
        self.status.setStyleSheet("color: #8fffb0;")

        choose = QPushButton("📁  SELECT SCRIPT")
        choose.clicked.connect(self.choose_script)

        row = QHBoxLayout()
        self.start = QPushButton("▶  START")
        self.start.setObjectName("start")
        self.start.clicked.connect(self.start_script)
        self.stop = QPushButton("■  STOP")
        self.stop.setObjectName("stop")
        self.stop.clicked.connect(self.stop_script)
        row.addWidget(self.start)
        row.addWidget(self.stop)

        c.addWidget(QLabel("ACTIVE SCRIPT"))
        c.addWidget(self.path_label)
        c.addWidget(choose)
        c.addLayout(row)
        c.addWidget(self.status)
        layout.addWidget(card)

        footer = QLabel("AutoHotkey v2 required • Generic launcher")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: rgba(235,240,255,95);")
        layout.addWidget(footer)

    def load_script(self):
        if CONFIG.exists():
            try:
                return json.loads(CONFIG.read_text(encoding="utf-8")).get("script", "")
            except: pass
        return ""

    def save_script(self):
        CONFIG.write_text(json.dumps({"script": self.script}), encoding="utf-8")

    def refresh_path(self):
        self.path_label.setText(self.script if self.script else "No script selected")

    def choose_script(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select AutoHotkey Script", str(APP_DIR), "AutoHotkey Script (*.ahk)")
        if path:
            self.script = path
            self.save_script()
            self.refresh_path()
            self.status.setText("● SCRIPT SELECTED")
            self.status.setStyleSheet("color: #9ec8ff;")

    def ahk_exe(self):
        candidates = [
            Path(os.environ.get("ProgramFiles", "")) / "AutoHotkey" / "v2" / "AutoHotkey64.exe",
            Path(os.environ.get("ProgramFiles", "")) / "AutoHotkey" / "AutoHotkey.exe",
        ]
        for p in candidates:
            if p.exists(): return str(p)
        return "AutoHotkey64.exe"

    def start_script(self):
        if not self.script or not Path(self.script).exists():
            self.status.setText("● SELECT A VALID .AHK FILE")
            self.status.setStyleSheet("color: #ff9b9b;")
            return
        self.stop_script(silent=True)
        try:
            self.proc = subprocess.Popen([self.ahk_exe(), self.script])
            self.status.setText("● RUNNING")
            self.status.setStyleSheet("color: #8fffb0;")
        except Exception:
            self.status.setText("● AUTOHOTKEY v2 NOT FOUND")
            self.status.setStyleSheet("color: #ff9b9b;")

    def stop_script(self, silent=False):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
        self.proc = None
        if not silent:
            self.status.setText("● STOPPED")
            self.status.setStyleSheet("color: #ffd58a;")

    def closeEvent(self, e):
        self.stop_script(silent=True)
        e.accept()

app = QApplication(sys.argv)

app.setApplicationName("Huda-Launcher-System_AHK")

# Load icon
icon_path = resource_path("icon.ico")
app_icon = QIcon(icon_path)

# Set icon untuk seluruh aplikasi
app.setWindowIcon(app_icon)

w = Window()

# Set icon khusus window
w.setWindowIcon(app_icon)

w.show()

sys.exit(app.exec())
