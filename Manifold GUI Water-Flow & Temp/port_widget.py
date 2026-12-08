from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QLineEdit,
    QHBoxLayout, QFrame
)
from PyQt5.QtCore import Qt, QTimer
from settings import load_names, save_names


class PortWidget(QWidget):
    def __init__(self, port_number, index):
        super().__init__()

        self.port_number = port_number
        self.index = index
        self.names = load_names()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        # Card container
        self.card = QFrame()
        self.card.setObjectName("portCard")
        self.card_layout = QVBoxLayout()
        self.card_layout.setSpacing(10)
        self.card_layout.setContentsMargins(14, 12, 14, 12)
        self.card.setLayout(self.card_layout)
        main_layout.addWidget(self.card)

        # Card styles scoped strictly to #portCard so child QLabels don't inherit borders
        self.normal_style = """
        QFrame#portCard {
            border: 1.5px solid #CBD5E1;
            border-radius: 10px;
            background-color: #FFFFFF;
        }
        """

        self.alert_style = """
        QFrame#portCard {
            border: 2px solid #DC2626;
            border-radius: 10px;
            background-color: #FEF2F2;
        }
        """

        self.card.setStyleSheet(self.normal_style)

        # 1. Header row: Port badge + Editable Name + Status pill
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        self.port_badge = QLabel(f"P{port_number}")
        self.port_badge.setAlignment(Qt.AlignCenter)
        self.port_badge.setFixedSize(28, 24)
        self.port_badge.setStyleSheet("""
            background-color: #E0F2FE;
            color: #0066B2;
            font-size: 11px;
            font-weight: bold;
            border-radius: 5px;
        """)

        saved_name = self.names.get(str(index), f"Port {port_number}")
        self.name = QLineEdit(saved_name)
        self.name.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 5px;
                color: #0F172A;
                font-size: 14px;
                font-weight: bold;
                padding: 2px 4px;
            }
            QLineEdit:hover {
                border: 1px solid #CBD5E1;
                background-color: #F8FAFC;
            }
            QLineEdit:focus {
                border: 1.5px solid #0066B2;
                background-color: #FFFFFF;
            }
        """)
        self.name.editingFinished.connect(self.save_name)

        self.status_badge = QFrame()
        self.status_badge.setObjectName("statusBadge")
        self.status_badge.setFixedHeight(24)
        status_layout = QHBoxLayout()
        status_layout.setContentsMargins(8, 3, 8, 3)
        status_layout.setSpacing(5)
        self.status_badge.setLayout(status_layout)

        self.status_circle = QLabel()
        self.status_circle.setFixedSize(8, 8)
        self.status_text = QLabel("OFF")
        status_layout.addWidget(self.status_circle)
        status_layout.addWidget(self.status_text)

        header_layout.addWidget(self.port_badge)
        header_layout.addWidget(self.name, 1)
        header_layout.addWidget(self.status_badge)
        self.card_layout.addLayout(header_layout)

        # Divider
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background-color: #E2E8F0; border: none;")
        self.card_layout.addWidget(divider)

        # 2. Telemetry metrics (Flow & Temp side by side)
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(8)

        flow_box, self.flow = self._create_metric_box("FLOW RATE", "0.0 L/min", "#0066B2")
        temp_box, self.temp = self._create_metric_box("TEMPERATURE", "0.0 °C", "#0F172A")

        metrics_layout.addWidget(flow_box, 1)
        metrics_layout.addWidget(temp_box, 1)
        self.card_layout.addLayout(metrics_layout)

        # 3. Flow limit control row
        limit_row = QHBoxLayout()
        limit_row.setSpacing(8)

        self.flow_limit = 0.0
        self.limit_label = QLabel(f"Limit: {self.flow_limit:.1f} L/min")
        self.limit_label.setStyleSheet("""
            background-color: transparent;
            color: #475569;
            font-size: 12px;
            font-weight: 600;
        """)

        self.set_flow = QLineEdit()
        self.set_flow.setPlaceholderText("Set limit...")
        self.set_flow.setAlignment(Qt.AlignCenter)
        self.set_flow.setFixedWidth(92)
        self.set_flow.setStyleSheet("""
            QLineEdit {
                background-color: #F8FAFC;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                color: #0F172A;
                font-size: 12px;
                padding: 3px 6px;
            }
            QLineEdit:focus {
                border: 1.5px solid #0066B2;
                background-color: #FFFFFF;
            }
        """)
        self.set_flow.editingFinished.connect(self.update_flow_limit)

        limit_row.addWidget(self.limit_label, 1)
        limit_row.addWidget(self.set_flow)
        self.card_layout.addLayout(limit_row)

        # 4. Fixed-height notification footer
        self.notification = QLabel("Normal")
        self.notification.setAlignment(Qt.AlignCenter)
        self.notification.setFixedHeight(22)
        self.notification.setStyleSheet("""
            background-color: #F1F5F9;
            color: #64748B;
            font-size: 11px;
            font-weight: 600;
            border-radius: 5px;
        """)
        self.card_layout.addWidget(self.notification)

        self.set_status(False)

        # Blink timer for low-flow alert
        self.blink = False
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.toggle_blink)

    def _create_metric_box(self, title, initial_value, value_color):
        box = QFrame()
        box.setObjectName("metricBox")
        box.setStyleSheet("""
            QFrame#metricBox {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 7px;
            }
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        box.setLayout(layout)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            background-color: transparent;
            color: #64748B;
            font-size: 10px;
            font-weight: bold;
            letter-spacing: 0.5px;
        """)

        value_label = QLabel(initial_value)
        value_label.setStyleSheet(f"""
            background-color: transparent;
            color: {value_color};
            font-size: 15px;
            font-weight: bold;
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        return box, value_label

    def save_name(self):
        self.names[str(self.index)] = self.name.text()
        save_names(self.names)

    def set_status(self, ok):
        if ok:
            dot_color = "#16A34A"
            bg_color = "#DCFCE7"
            text_color = "#166534"
            text = "OK"
        else:
            dot_color = "#DC2626"
            bg_color = "#FEE2E2"
            text_color = "#991B1B"
            text = "OFF"

        self.status_badge.setStyleSheet(f"""
            QFrame#statusBadge {{
                background-color: {bg_color};
                border-radius: 10px;
            }}
        """)
        self.status_circle.setStyleSheet(
            f"background-color: {dot_color}; border-radius: 4px;"
        )
        self.status_text.setText(text)
        self.status_text.setStyleSheet(f"""
            background-color: transparent;
            color: {text_color};
            font-size: 11px;
            font-weight: bold;
        """)

    def update_flow_limit(self):
        text = self.set_flow.text().strip()
        if not text:
            return
        try:
            self.flow_limit = float(text)
        except ValueError:
            self.flow_limit = 16.0

        self.limit_label.setText(f"Limit: {self.flow_limit:.1f} L/min")

    def toggle_blink(self):
        if self.blink:
            self.card.setStyleSheet(self.alert_style)
        else:
            self.card.setStyleSheet(self.normal_style)
        self.blink = not self.blink

    def update_data(self, flow, temp, status):
        self.flow.setText(f"{flow:.1f} L/min")
        self.temp.setText(f"{temp:.1f} °C")
        self.set_status(status > 0)

        # LOW FLOW ALERT
        if flow < self.flow_limit:
            self.notification.setText(f"⚠ Low Flow ({flow:.1f} L/min)")
            self.notification.setStyleSheet("""
                background-color: #FEE2E2;
                color: #B91C1C;
                font-size: 11px;
                font-weight: bold;
                border-radius: 5px;
            """)
            self.flow.setStyleSheet("""
                background-color: transparent;
                color: #DC2626;
                font-size: 15px;
                font-weight: bold;
            """)

            if not self.blink_timer.isActive():
                self.blink_timer.start(500)
        else:
            self.notification.setText("Normal")
            self.notification.setStyleSheet("""
                background-color: #F1F5F9;
                color: #64748B;
                font-size: 11px;
                font-weight: 600;
                border-radius: 5px;
            """)
            self.flow.setStyleSheet("""
                background-color: transparent;
                color: #0066B2;
                font-size: 15px;
                font-weight: bold;
            """)

            if self.blink_timer.isActive():
                self.blink_timer.stop()

            self.card.setStyleSheet(self.normal_style)
