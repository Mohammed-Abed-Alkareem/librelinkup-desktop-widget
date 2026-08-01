import sys
import os
import logging
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QLabel, QWidget, QVBoxLayout, QHBoxLayout,
    QFrame, QMenu, QPushButton, QSystemTrayIcon, QStyle,
    QDialog, QLineEdit, QCheckBox, QMessageBox
)
from PyQt6.QtCore import QTimer, Qt, QThread, pyqtSignal, QPoint, QPointF, QRectF, QSettings
from PyQt6.QtGui import (
    QFont, QAction, QCursor, QPainter, QPainterPath, QColor, QPen,
    QBrush, QLinearGradient, QIcon, QPixmap
)
from pylibrelinkup import PyLibreLinkUp

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Trend arrows map
TREND_ARROWS = {
    1: "↓↓", # Falling fast
    2: "↓",  # Falling
    3: "→",  # Steady
    4: "↑",  # Rising
    5: "↑↑"  # Rising fast
}

def load_saved_credentials():
    """Loads saved email, password, and remember_me flag from Windows Registry (QSettings)."""
    settings = QSettings("LibreLinkUp", "GlucoseWidget")
    remember = settings.value("remember_me", False, type=bool)
    email = settings.value("email", "", type=str)
    password = settings.value("password", "", type=str)
    if remember and email and password:
        return email, password, remember
    return "", "", False


def save_credentials(email: str, password: str, remember: bool):
    """Saves or clears email and password in Windows Registry based on 'Remember Me'."""
    settings = QSettings("LibreLinkUp", "GlucoseWidget")
    if remember:
        settings.setValue("email", email)
        settings.setValue("password", password)
        settings.setValue("remember_me", True)
    else:
        settings.remove("email")
        settings.remove("password")
        settings.setValue("remember_me", False)


class SettingsDialog(QDialog):
    """Modern dark-themed Settings/Login dialog for configuring LibreLinkUp credentials."""
    def __init__(self, parent=None, email="", password="", remember=True):
        super().__init__(parent)
        self.setWindowTitle("LibreLinkUp Settings")
        icon = get_app_icon()
        if icon and not icon.isNull():
            self.setWindowIcon(icon)
        self.setFixedWidth(330)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowCloseButtonHint)
        self.setStyleSheet("""
            QDialog {
                background-color: #161B22;
                color: #C9D1D9;
            }
            QLabel {
                color: #C9D1D9;
                font-size: 13px;
            }
            QLineEdit {
                background-color: #0D1117;
                border: 1px solid #30363D;
                border-radius: 6px;
                color: #F0F6FC;
                padding: 7px 10px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #58A6FF;
            }
            QCheckBox {
                color: #C9D1D9;
                font-size: 12px;
                spacing: 6px;
            }
            QPushButton#SaveBtn {
                background-color: #238636;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 7px 16px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton#SaveBtn:hover {
                background-color: #2EA043;
            }
            QPushButton#CancelBtn {
                background-color: #21262D;
                color: #C9D1D9;
                border: 1px solid #30363D;
                border-radius: 6px;
                padding: 7px 16px;
                font-size: 13px;
            }
            QPushButton#CancelBtn:hover {
                background-color: #30363D;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        header_lbl = QLabel("LibreLinkUp Account", self)
        header_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header_lbl.setStyleSheet("color: #58A6FF; margin-bottom: 2px;")
        layout.addWidget(header_lbl)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(8)

        form_layout.addWidget(QLabel("Email Address:"))
        self.email_input = QLineEdit(self)
        self.email_input.setPlaceholderText("name@example.com")
        self.email_input.setText(email)
        form_layout.addWidget(self.email_input)

        form_layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit(self)
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setText(password)
        form_layout.addWidget(self.password_input)

        self.remember_cb = QCheckBox("Remember Me (Save credentials)", self)
        self.remember_cb.setChecked(remember)
        form_layout.addWidget(self.remember_cb)

        layout.addLayout(form_layout)

        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel", self)
        cancel_btn.setObjectName("CancelBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save & Connect", self)
        save_btn.setObjectName("SaveBtn")
        save_btn.clicked.connect(self.on_save)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def on_save(self):
        if not self.email_input.text().strip() or not self.password_input.text():
            QMessageBox.warning(self, "Missing Credentials", "Please enter both Email and Password.")
            return
        self.accept()

    def get_data(self):
        return (
            self.email_input.text().strip(),
            self.password_input.text(),
            self.remember_cb.isChecked()
        )


def create_vector_icon(name: str, color_str: str = "#58A6FF", size: int = 24) -> QIcon:
    """Generates ultra-crisp vector QIcons programmatically using QPainter."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    color = QColor(color_str)
    pen = QPen(color, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    
    s = float(size)
    
    if name == "settings":
        center = QPointF(s / 2, s / 2)
        radius = s * 0.30
        painter.drawEllipse(center, radius, radius)
        inner_r = s * 0.12
        painter.drawEllipse(center, inner_r, inner_r)
        for i in range(6):
            angle = i * 60
            painter.save()
            painter.translate(center)
            painter.rotate(angle)
            painter.drawLine(QPointF(0, -radius - 3), QPointF(0, -radius))
            painter.restore()

    elif name == "refresh":
        rect = QRectF(s * 0.18, s * 0.18, s * 0.64, s * 0.64)
        painter.drawArc(rect, 40 * 16, 280 * 16)
        painter.setBrush(QBrush(color))
        arrow = QPainterPath()
        arrow.moveTo(s * 0.70, s * 0.16)
        arrow.lineTo(s * 0.88, s * 0.28)
        arrow.lineTo(s * 0.68, s * 0.38)
        arrow.closeSubpath()
        painter.drawPath(arrow)

    elif name == "graph":
        path = QPainterPath()
        p1 = QPointF(s * 0.18, s * 0.72)
        p2 = QPointF(s * 0.42, s * 0.40)
        p3 = QPointF(s * 0.65, s * 0.58)
        p4 = QPointF(s * 0.85, s * 0.25)
        path.moveTo(p1)
        path.lineTo(p2)
        path.lineTo(p3)
        path.lineTo(p4)
        painter.drawPath(path)
        
        painter.setBrush(QBrush(color))
        for pt in [p1, p2, p3, p4]:
            painter.drawEllipse(pt, 2.2, 2.2)

    elif name == "eye":
        path = QPainterPath()
        path.moveTo(s * 0.15, s * 0.5)
        path.quadTo(s * 0.5, s * 0.18, s * 0.85, s * 0.5)
        path.quadTo(s * 0.5, s * 0.82, s * 0.15, s * 0.5)
        painter.drawPath(path)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(s * 0.5, s * 0.5), s * 0.15, s * 0.15)

    elif name == "hide":
        path = QPainterPath()
        path.moveTo(s * 0.15, s * 0.5)
        path.quadTo(s * 0.5, s * 0.18, s * 0.85, s * 0.5)
        path.quadTo(s * 0.5, s * 0.82, s * 0.15, s * 0.5)
        painter.drawPath(path)
        painter.setPen(QPen(QColor("#FF4D4D"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(s * 0.2, s * 0.8), QPointF(s * 0.8, s * 0.2))

    elif name == "exit":
        painter.setPen(QPen(QColor("#FF4D4D"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawEllipse(QPointF(s * 0.5, s * 0.5), s * 0.35, s * 0.35)
        painter.drawLine(QPointF(s * 0.36, s * 0.36), QPointF(s * 0.64, s * 0.64))
        painter.drawLine(QPointF(s * 0.64, s * 0.36), QPointF(s * 0.36, s * 0.64))

    elif name == "drop":
        path = QPainterPath()
        path.moveTo(s * 0.5, s * 0.15)
        path.cubicTo(s * 0.25, s * 0.5, s * 0.25, s * 0.75, s * 0.5, s * 0.85)
        path.cubicTo(s * 0.75, s * 0.75, s * 0.75, s * 0.5, s * 0.5, s * 0.15)
        painter.setBrush(QBrush(color))
        painter.drawPath(path)

    painter.end()
    return QIcon(pixmap)


def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev mode and Nuitka standalone binary."""
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    candidate = os.path.join(base_path, relative_path)
    if os.path.exists(candidate):
        return candidate

    exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    candidate = os.path.join(exe_dir, relative_path)
    if os.path.exists(candidate):
        return candidate

    if os.path.exists(relative_path):
        return os.path.abspath(relative_path)
        
    return relative_path


def get_app_icon() -> QIcon:
    """Returns QIcon using icon.ico or icon.png, fallback to generated vector drop icon."""
    for filename in ["icon.ico", "icon.png"]:
        path = get_resource_path(filename)
        if os.path.exists(path):
            icon = QIcon(path)
            if not icon.isNull():
                return icon
    return create_vector_icon("drop", "#00E676", 32)


def generate_tray_icon_pixmap(val_str: str, color_hex: str) -> QIcon:
    """Generates a dynamic high-DPI 64x64 taskbar system tray icon showing the current glucose value."""
    size = 64
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    
    # Outer dark shadow ring
    painter.setBrush(QBrush(QColor(10, 15, 25, 180)))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(2, 2, 60, 60), 16, 16)
    
    # Sleek gradient squircle
    base_color = QColor(color_hex)
    darker_color = base_color.darker(130)
    
    gradient = QLinearGradient(0, 4, 0, 60)
    gradient.setColorAt(0.0, base_color)
    gradient.setColorAt(1.0, darker_color)
    
    painter.setBrush(QBrush(gradient))
    painter.setPen(QPen(QColor(255, 255, 255, 70), 1.5))
    painter.drawRoundedRect(QRectF(4, 4, 56, 56), 14, 14)
    
    # Subtle inner glow / top shine
    shine_path = QPainterPath()
    shine_path.addRoundedRect(QRectF(4, 4, 56, 26), 14, 14)
    shine_grad = QLinearGradient(0, 4, 0, 30)
    shine_grad.setColorAt(0.0, QColor(255, 255, 255, 75))
    shine_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.fillPath(shine_path, QBrush(shine_grad))
    
    # Main Glucose Text inside tray icon
    painter.setPen(QPen(QColor(255, 255, 255)))
    font = QFont("Segoe UI", 20, QFont.Weight.Bold)
    if len(val_str) > 3:
        font.setPointSize(15)
    elif len(val_str) > 2:
        font.setPointSize(18)
        
    painter.setFont(font)
    
    # Draw drop shadow for text
    painter.setPen(QPen(QColor(0, 0, 0, 140)))
    painter.drawText(QRectF(1, 6, 64, 56), Qt.AlignmentFlag.AlignCenter, val_str)
    
    # Draw main white text
    painter.setPen(QPen(QColor(255, 255, 255)))
    painter.drawText(QRectF(0, 4, 64, 56), Qt.AlignmentFlag.AlignCenter, val_str)
    
    painter.end()
    
    return QIcon(pixmap)


class FetchWorker(QThread):
    """Background thread to handle network API calls asynchronously."""
    data_fetched = pyqtSignal(float, int, list)
    error_occurred = pyqtSignal(str)
    status_changed = pyqtSignal(str)

    def __init__(self, email, password, client=None, patient=None):
        super().__init__()
        self.email = email
        self.password = password
        self.client = client
        self.patient = patient

    def run(self):
        try:
            if self.client is None or self.patient is None:
                self.status_changed.emit("Connecting...")
                logging.info("Authenticating with LibreLinkUp...")
                self.client = PyLibreLinkUp(email=self.email, password=self.password)
                self.client.authenticate()
                patients = self.client.get_patients()
                if not patients:
                    self.error_occurred.emit("No patient found")
                    return
                self.patient = patients[0]
                logging.info(f"Connected to patient: {self.patient}")

            self.status_changed.emit("Fetching reading & graph...")
            latest = self.client.latest(patient_identifier=self.patient)
            val = float(latest.value)
            trend_code = int(getattr(latest, 'trend_type', 3))

            graph_data = self.client.graph(patient_identifier=self.patient)
            parsed_graph = []
            for point in graph_data:
                ts = getattr(point, 'timestamp', datetime.now())
                v = float(getattr(point, 'value', 0.0))
                parsed_graph.append((ts, v))

            logging.info(f"DATA PULLED: Latest={val} mg/dL, GraphPoints={len(parsed_graph)}")
            self.data_fetched.emit(val, trend_code, parsed_graph)

        except Exception as e:
            logging.error(f"Error in LibreLinkUp fetch worker: {e}")
            self.client = None
            self.patient = None
            self.error_occurred.emit("Connection Failed")


class GlucoseGraphWidget(QWidget):
    """Custom high-performance antialiased QPainter graph widget."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []
        self.hover_point = None
        self.setMouseTracking(True)

    def set_data(self, points):
        self.points = points
        self.update()

    def mouseMoveEvent(self, event):
        if not self.points:
            return
        
        w = self.width()
        left_m, right_m = 32, 10
        graph_w = w - left_m - right_m

        x = event.position().x()
        if left_m <= x <= w - right_m and len(self.points) > 1:
            idx = int(round((x - left_m) / graph_w * (len(self.points) - 1)))
            idx = max(0, min(len(self.points) - 1, idx))
            self.hover_point = (idx, self.points[idx])
        else:
            self.hover_point = None
        self.update()

    def leaveEvent(self, event):
        self.hover_point = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        left_m, right_m, top_m, bottom_m = 32, 10, 15, 22
        graph_w = w - left_m - right_m
        graph_h = h - top_m - bottom_m

        if not self.points or len(self.points) < 2:
            painter.setPen(QPen(QColor(150, 150, 150), 1))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No graph data available")
            return

        values = [p[1] for p in self.points]
        min_v = min(values)
        max_v = max(values)
        
        y_min = min(40.0, min_v - 10)
        y_max = max(220.0, max_v + 20)

        def val_to_y(v):
            ratio = (v - y_min) / (y_max - y_min)
            return top_m + graph_h * (1.0 - ratio)

        def idx_to_x(i):
            ratio = i / (len(self.points) - 1)
            return left_m + ratio * graph_w

        # Target Range Band (70 - 180 mg/dL)
        y_70 = val_to_y(70)
        y_180 = val_to_y(180)
        target_rect = QRectF(left_m, max(top_m, y_180), graph_w, min(top_m + graph_h, y_70) - max(top_m, y_180))
        painter.fillRect(target_rect, QBrush(QColor(0, 230, 118, 25)))

        # Reference Lines
        painter.setFont(QFont("Segoe UI", 7))
        for ref_val, color_hex in [(70, "#00E676"), (180, "#FFB302")]:
            ry = val_to_y(ref_val)
            if top_m <= ry <= top_m + graph_h:
                painter.setPen(QPen(QColor(color_hex).lighter(120), 1, Qt.PenStyle.DashLine))
                painter.drawLine(int(left_m), int(ry), int(w - right_m), int(ry))
                painter.setPen(QPen(QColor(color_hex), 1))
                painter.drawText(2, int(ry + 3), f"{ref_val}")

        # Time labels
        painter.setPen(QPen(QColor(139, 148, 158), 1))
        t_first = self.points[0][0].strftime("%H:%M") if isinstance(self.points[0][0], datetime) else ""
        t_last = self.points[-1][0].strftime("%H:%M") if isinstance(self.points[-1][0], datetime) else ""
        painter.drawText(int(left_m), int(h - 4), t_first)
        painter.drawText(int(w - right_m - 30), int(h - 4), t_last)

        # Smooth Curve
        path = QPainterPath()
        start_x = idx_to_x(0)
        start_y = val_to_y(values[0])
        path.moveTo(start_x, start_y)

        coords = []
        for i, val in enumerate(values):
            cx = idx_to_x(i)
            cy = val_to_y(val)
            coords.append((cx, cy))
            if i > 0:
                prev_x, prev_y = coords[i-1]
                ctrl_x1 = prev_x + (cx - prev_x) / 2
                ctrl_y1 = prev_y
                ctrl_x2 = prev_x + (cx - prev_x) / 2
                ctrl_y2 = cy
                path.cubicTo(ctrl_x1, ctrl_y1, ctrl_x2, ctrl_y2, cx, cy)

        # Gradient Fill Under Curve
        fill_path = QPainterPath(path)
        fill_path.lineTo(w - right_m, top_m + graph_h)
        fill_path.lineTo(left_m, top_m + graph_h)
        fill_path.closeSubpath()

        gradient = QLinearGradient(0, top_m, 0, top_m + graph_h)
        gradient.setColorAt(0.0, QColor(0, 230, 118, 80))
        gradient.setColorAt(1.0, QColor(0, 230, 118, 0))
        painter.fillPath(fill_path, QBrush(gradient))

        pen = QPen(QColor(0, 230, 118), 2)
        painter.setPen(pen)
        painter.drawPath(path)

        # Hover Tooltip
        if self.hover_point:
            h_idx, (h_ts, h_val) = self.hover_point
            hx = idx_to_x(h_idx)
            hy = val_to_y(h_val)

            painter.setPen(QPen(QColor(255, 255, 255, 160), 1, Qt.PenStyle.DotLine))
            painter.drawLine(int(hx), top_m, int(hx), top_m + graph_h)

            painter.setBrush(QBrush(QColor(255, 255, 255)))
            painter.setPen(QPen(QColor(0, 230, 118), 2))
            painter.drawEllipse(QPoint(int(hx), int(hy)), 4, 4)

            ts_str = h_ts.strftime("%H:%M") if isinstance(h_ts, datetime) else ""
            tip_text = f"{int(h_val)} mg/dL ({ts_str})"
            
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.setPen(QPen(QColor(255, 255, 255)))
            tip_w = 110
            tip_x = max(left_m, min(w - right_m - tip_w, hx - tip_w / 2))
            tip_rect = QRectF(tip_x, top_m - 2, tip_w, 18)
            
            painter.fillRect(tip_rect, QBrush(QColor(20, 25, 35, 230)))
            painter.drawText(tip_rect, Qt.AlignmentFlag.AlignCenter, tip_text)


class GlucoseWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.client = None
        self.patient = None
        self.worker = None
        self.graph_expanded = True

        # Load saved credentials from Windows Registry
        self.email, self.password, self.remember_me = load_saved_credentials()

        self.init_ui()
        self.init_tray()
        
        # Check credentials on startup
        if not self.email or not self.password:
            # Prompt user to enter credentials if not saved
            QTimer.singleShot(100, self.open_settings_dialog)
        else:
            # Initial fetch
            self.trigger_update()

        # Refresh timer (2 minutes)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.trigger_update)
        self.timer.start(120000)

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.set_widget_size()

        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        self.card = QFrame(self)
        self.card.setObjectName("Card")
        self.card.setStyleSheet("""
            QFrame#Card {
                background-color: rgba(22, 27, 34, 0.94);
                border: 1px solid rgba(255, 255, 255, 0.18);
                border-radius: 16px;
            }
        """)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(12, 10, 12, 10)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        self.reading_label = QLabel("Loading...", self.card)
        self.reading_label.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        self.reading_label.setStyleSheet("color: #00E676; background: transparent;")
        
        self.toggle_btn = QPushButton(self.card)
        self.toggle_btn.setIcon(create_vector_icon("graph", "#58A6FF", 22))
        self.toggle_btn.setFixedSize(30, 30)
        self.toggle_btn.setToolTip("Toggle Graph View")
        self.toggle_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.2);
                border: 1px solid rgba(88, 166, 255, 0.5);
            }
        """)
        self.toggle_btn.clicked.connect(self.toggle_graph)

        header_layout.addWidget(self.reading_label)
        header_layout.addStretch()
        header_layout.addWidget(self.toggle_btn)

        self.sub_label = QLabel("Connecting to LibreLinkUp...", self.card)
        self.sub_label.setFont(QFont("Segoe UI", 9))
        self.sub_label.setStyleSheet("color: #8B949E; background: transparent;")

        self.graph_widget = GlucoseGraphWidget(self.card)
        self.graph_widget.setFixedHeight(120)

        card_layout.addLayout(header_layout)
        card_layout.addWidget(self.sub_label)
        card_layout.addWidget(self.graph_widget)

        main_layout.addWidget(self.card)

        self.old_pos = None
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def init_tray(self):
        """Initializes Windows System Tray Notification Area Icon."""
        self.tray_icon = QSystemTrayIcon(self)
        initial_icon = generate_tray_icon_pixmap("...", "#00E676")
        self.tray_icon.setIcon(initial_icon)
        self.tray_icon.setToolTip("LibreLinkUp Glucose Monitor")

        tray_menu = QMenu(self)
        tray_menu.setStyleSheet("""
            QMenu {
                background-color: #161B22;
                color: #F0F6FC;
                border: 1px solid rgba(255, 255, 255, 0.18);
                border-radius: 10px;
                padding: 5px;
            }
            QMenu::item {
                padding: 7px 22px 7px 10px;
                border-radius: 6px;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: rgba(88, 166, 255, 0.15);
                color: #58A6FF;
            }
            QMenu::separator {
                height: 1px;
                background-color: rgba(255, 255, 255, 0.12);
                margin: 4px 6px;
            }
        """)
        
        show_action = QAction(create_vector_icon("eye", "#58A6FF"), "Show / Hide Widget", self)
        show_action.triggered.connect(self.toggle_visibility)
        
        settings_action = QAction(create_vector_icon("settings", "#58A6FF"), "Settings / Account", self)
        settings_action.triggered.connect(self.open_settings_dialog)

        refresh_action = QAction(create_vector_icon("refresh", "#00E676"), "Refresh Now", self)
        refresh_action.triggered.connect(self.trigger_update)

        exit_action = QAction(create_vector_icon("exit", "#FF4D4D"), "Exit App", self)
        exit_action.triggered.connect(self.quit_app)

        tray_menu.addAction(show_action)
        tray_menu.addAction(settings_action)
        tray_menu.addAction(refresh_action)
        tray_menu.addSeparator()
        tray_menu.addAction(exit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.tray_icon.show()

    def quit_app(self):
        """Cleanly quits the application without getting stuck on worker threads or tray icon."""
        logging.info("Exiting application...")
        if hasattr(self, 'timer') and self.timer:
            self.timer.stop()
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.hide()
        if hasattr(self, 'worker') and self.worker and self.worker.isRunning():
            self.worker.requestInterruption()
            self.worker.quit()
            self.worker.wait(300)
        QApplication.quit()
        sys.exit(0)

    def closeEvent(self, event):
        self.quit_app()
        event.accept()

    def open_settings_dialog(self):
        """Opens the Settings dialog for changing Email/Password/Remember Me."""
        dlg = SettingsDialog(self, email=self.email, password=self.password, remember=self.remember_me)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            email, password, remember = dlg.get_data()
            save_credentials(email, password, remember)
            self.email = email
            self.password = password
            self.remember_me = remember
            self.client = None
            self.patient = None
            self.reading_label.setText("Loading...")
            self.sub_label.setText("Authenticating with new credentials...")
            self.trigger_update()

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:  # Single click
            self.toggle_visibility()

    def set_widget_size(self):
        if self.graph_expanded:
            self.setFixedSize(310, 210)
        else:
            self.setFixedSize(250, 100)

    def toggle_graph(self):
        self.graph_expanded = not self.graph_expanded
        self.graph_widget.setVisible(self.graph_expanded)
        self.set_widget_size()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos is not None:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

    def show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #161B22;
                color: #F0F6FC;
                border: 1px solid rgba(255, 255, 255, 0.18);
                border-radius: 10px;
                padding: 5px;
            }
            QMenu::item {
                padding: 7px 22px 7px 10px;
                border-radius: 6px;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: rgba(88, 166, 255, 0.15);
                color: #58A6FF;
            }
            QMenu::separator {
                height: 1px;
                background-color: rgba(255, 255, 255, 0.12);
                margin: 4px 6px;
            }
        """)

        settings_action = QAction(create_vector_icon("settings", "#58A6FF"), "Settings / Account", self)
        settings_action.triggered.connect(self.open_settings_dialog)

        refresh_action = QAction(create_vector_icon("refresh", "#00E676"), "Refresh Now", self)
        refresh_action.triggered.connect(self.trigger_update)
        
        graph_action = QAction(create_vector_icon("graph", "#58A6FF"), "Toggle Graph View", self)
        graph_action.triggered.connect(self.toggle_graph)

        hide_action = QAction(create_vector_icon("hide", "#8B949E"), "Hide to Tray", self)
        hide_action.triggered.connect(self.hide)

        exit_action = QAction(create_vector_icon("exit", "#FF4D4D"), "Exit App", self)
        exit_action.triggered.connect(self.quit_app)

        menu.addAction(settings_action)
        menu.addAction(refresh_action)
        menu.addAction(graph_action)
        menu.addAction(hide_action)
        menu.addSeparator()
        menu.addAction(exit_action)
        menu.exec(QCursor.pos())

    def trigger_update(self):
        if not self.email or not self.password:
            self.reading_label.setText("Setup Required")
            self.sub_label.setText("Right-click -> Settings to configure account")
            return

        if self.worker is not None and self.worker.isRunning():
            logging.info("Fetch worker is already running, skipping trigger.")
            return

        self.worker = FetchWorker(self.email, self.password, client=self.client, patient=self.patient)
        self.worker.status_changed.connect(self.on_status_change)
        self.worker.data_fetched.connect(self.on_data_fetched)
        self.worker.error_occurred.connect(self.on_error)
        self.worker.start()

    def on_status_change(self, status_msg: str):
        if self.reading_label.text() in ["Loading...", "Error", "Connection Failed", "Setup Required"]:
            self.sub_label.setText(status_msg)

    def on_data_fetched(self, val: float, trend_code: int, graph_points: list):
        if self.worker:
            self.client = self.worker.client
            self.patient = self.worker.patient

        arrow = TREND_ARROWS.get(trend_code, "→")
        display_val = int(val) if val.is_integer() else f"{val:.1f}"
        
        # Display reading
        self.reading_label.setText(f"{display_val} {arrow}")

        now_str = datetime.now().strftime("%H:%M:%S")
        self.sub_label.setText(f"Updated at {now_str}")

        # Color coding
        if val < 70:
            color = "#FF4D4D"  # Red for Low
        elif val > 180:
            color = "#FFB302"  # Yellow/Orange for High
        else:
            color = "#00E676"  # Green for Target
            
        self.reading_label.setStyleSheet(f"color: {color}; background: transparent;")

        # Update Windows System Tray Icon with live reading & color badge
        tray_icon = generate_tray_icon_pixmap(str(int(val)), color)
        self.tray_icon.setIcon(tray_icon)
        self.tray_icon.setToolTip(f"Glucose: {display_val} mg/dL {arrow} ({now_str})")

        # Update Graph canvas
        if graph_points:
            self.graph_widget.set_data(graph_points)

    def on_error(self, error_msg: str):
        if self.reading_label.text() in ["Loading...", "Error"]:
            self.reading_label.setText("Error")
        self.sub_label.setText(error_msg)


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LibreLinkUp.GlucoseWidget.1.0")
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setOrganizationName("LibreLinkUp")
    app.setApplicationName("GlucoseWidget")
    
    app_icon = get_app_icon()
    if app_icon and not app_icon.isNull():
        app.setWindowIcon(app_icon)
    
    # Don't quit when widget window is closed/hidden to system tray
    app.setQuitOnLastWindowClosed(False)
    
    widget = GlucoseWidget()
    if app_icon and not app_icon.isNull():
        widget.setWindowIcon(app_icon)
    widget.show()
    sys.exit(app.exec())