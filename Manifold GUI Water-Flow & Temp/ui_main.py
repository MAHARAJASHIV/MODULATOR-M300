import os
import sys
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QGridLayout, QApplication, QVBoxLayout,
    QHBoxLayout, QLabel, QFrame
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap, QIcon
from port_widget import PortWidget
from modbus_client import ModbusReader, IP, PORT
from settings import get_file_path


def _resolve_resource(filename):
    """Resolve resource path for both script execution and PyInstaller bundles."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        meipass_path = os.path.join(sys._MEIPASS, filename)
        if os.path.exists(meipass_path):
            return meipass_path
    return get_file_path(filename)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("SAMEER — Manifold Water-Flow & Temperature Monitor")

        logo_path = _resolve_resource("sameer_logo.png")
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))

        screen = QApplication.primaryScreen().availableGeometry()
        width = max(1080, int(screen.width() * 0.72))
        height = max(660, int(screen.height() * 0.70))
        x = screen.x() + (screen.width() - width) // 2
        y = screen.y() + (screen.height() - height) // 2
        self.setGeometry(x, y, width, height)
        self.setMinimumSize(980, 620)

        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(18, 16, 18, 14)
        root_layout.setSpacing(14)
        self.setLayout(root_layout)

        # Top SAMEER Header Bar
        header_bar = self._build_header(logo_path)
        root_layout.addWidget(header_bar)

        # 2x4 Grid of Port Cards
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(14)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)

        self.ports = []
        for i in range(8):
            port = PortWidget(i + 1, i)
            self.ports.append(port)
            self.grid_layout.addWidget(port, i // 4, i % 4)
            self.grid_layout.setColumnStretch(i % 4, 1)

        self.grid_layout.setRowStretch(0, 1)
        self.grid_layout.setRowStretch(1, 1)
        root_layout.addLayout(self.grid_layout, 1)

        # Footer Status Bar
        footer_bar = self._build_footer()
        root_layout.addWidget(footer_bar)

        self.reader = ModbusReader()

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(2000)

    def _build_header(self, logo_path):
        header = QFrame()
        header.setObjectName("headerBar")
        header.setStyleSheet("""
            QFrame#headerBar {
                background-color: #FFFFFF;
                border: 1.5px solid #CBD5E1;
                border-bottom: 3px solid #0066B2;
                border-radius: 10px;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(18, 12, 18, 12)
        layout.setSpacing(14)
        header.setLayout(layout)

        # SAMEER Logo
        logo_label = QLabel()
        logo_label.setStyleSheet("background-color: transparent;")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            if not pixmap.isNull():
                scaled = pixmap.scaledToHeight(44, Qt.SmoothTransformation)
                logo_label.setPixmap(scaled)
        else:
            logo_label.setText("SAMEER")
            logo_label.setStyleSheet(
                "background-color: transparent; color: #0066B2; "
                "font-size: 20px; font-weight: bold;"
            )
        layout.addWidget(logo_label)

        # Vertical separator
        sep = QFrame()
        sep.setFixedWidth(2)
        sep.setFixedHeight(36)
        sep.setStyleSheet("background-color: #E2E8F0; border: none;")
        layout.addWidget(sep)

        # Title & Subtitle
        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title = QLabel("Manifold Water-Flow & Temperature Monitor")
        title.setStyleSheet("""
            background-color: transparent;
            color: #0F172A;
            font-size: 17px;
            font-weight: bold;
        """)

        subtitle = QLabel("SAMEER  •  8-Port Real-Time Modbus Telemetry")
        subtitle.setStyleSheet("""
            background-color: transparent;
            color: #0066B2;
            font-size: 12px;
            font-weight: 600;
        """)

        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box, 1)

        # Summary Badges
        self.active_summary = self._create_summary_pill("Active: 0 / 8", "#E0F2FE", "#0066B2")
        self.alert_summary = self._create_summary_pill("Alerts: 0", "#F1F5F9", "#475569")
        self.endpoint_pill = self._create_summary_pill(f"Modbus {IP}:{PORT}", "#F8FAFC", "#475569")

        layout.addWidget(self.active_summary)
        layout.addWidget(self.alert_summary)
        layout.addWidget(self.endpoint_pill)

        return header

    def _create_summary_pill(self, text, bg_color, text_color):
        pill = QLabel(text)
        pill.setAlignment(Qt.AlignCenter)
        pill.setStyleSheet(f"""
            background-color: {bg_color};
            color: {text_color};
            border: 1px solid #CBD5E1;
            border-radius: 14px;
            padding: 5px 12px;
            font-size: 12px;
            font-weight: bold;
        """)
        return pill

    def _build_footer(self):
        footer = QFrame()
        footer.setObjectName("footerBar")
        footer.setStyleSheet("""
            QFrame#footerBar {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
            }
        """)
        layout = QHBoxLayout()
        layout.setContentsMargins(14, 6, 14, 6)
        footer.setLayout(layout)

        left = QLabel("SAMEER Manifold Monitoring System  |  Polling Interval: 2.0 s")
        left.setStyleSheet("background-color: transparent; color: #64748B; font-size: 11px;")

        self.last_updated_label = QLabel("Last Update: Waiting for Modbus...")
        self.last_updated_label.setStyleSheet(
            "background-color: transparent; color: #475569; font-size: 11px; font-weight: 600;"
        )

        layout.addWidget(left, 1)
        layout.addWidget(self.last_updated_label)
        return footer

    def update_data(self):
        data = self.reader.read_ports()

        active_count = 0
        alert_count = 0

        for i, (flow, temp, status) in enumerate(data):
            self.ports[i].update_data(flow, temp, status)
            if status > 0:
                active_count += 1
            if flow < self.ports[i].flow_limit:
                alert_count += 1

        self.active_summary.setText(f"Active: {active_count} / {len(self.ports)}")

        if alert_count > 0:
            self.alert_summary.setText(f"Alerts: {alert_count}")
            self.alert_summary.setStyleSheet("""
                background-color: #FEE2E2;
                color: #B91C1C;
                border: 1px solid #FCA5A5;
                border-radius: 14px;
                padding: 5px 12px;
                font-size: 12px;
                font-weight: bold;
            """)
        else:
            self.alert_summary.setText("Alerts: 0")
            self.alert_summary.setStyleSheet("""
                background-color: #DCFCE7;
                color: #166534;
                border: 1px solid #86EFAC;
                border-radius: 14px;
                padding: 5px 12px;
                font-size: 12px;
                font-weight: bold;
            """)

        now_str = datetime.now().strftime("%H:%M:%S")
        self.last_updated_label.setText(f"Last Update: {now_str}")
