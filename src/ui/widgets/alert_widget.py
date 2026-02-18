from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem
from PyQt5.QtCore import Qt

class AlertWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Main container styling
        self.setStyleSheet("""
            AlertWidget {
                background-color: #1e1e2e;
                border-radius: 12px;
            }
        """)

        title = QLabel("Recent Alerts")
        title.setStyleSheet("color: #cdd6f4; font-weight: bold; font-size: 16px; margin: 10px 0 5px 10px;")
        layout.addWidget(title)
        
        self.alert_list = QListWidget()
        self.alert_list.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: transparent;
                outline: none;
            }
            QListWidget::item {
                border-bottom: 1px solid #313244;
                padding: 10px;
                margin: 0 5px;
            }
            QListWidget::item:last {
                border-bottom: none;
            }
        """)
        layout.addWidget(self.alert_list)

    def add_alert(self, message, severity="INFO"):
        item = QListWidgetItem(f"[{severity}] {message}")
        
        color = "#cdd6f4" # Default text
        if severity == "CRITICAL":
            color = "#f38ba8" # Red
        elif severity == "WARNING":
            color = "#f9e2af" # Yellow
        elif severity == "OK":
            color = "#a6e3a1" # Green
            
        item.setForeground(Qt.GlobalColor(Qt.white)) # Placeholder, setting color via stylesheet or brush is better but complex here
        # Simple color setting via QBrush if needed, but for now just text
        
        # Using HTML for color
        label = QLabel(f"<span style='color:{color}; font-weight:bold;'>[{severity}]</span> {message}")
        item.setSizeHint(label.sizeHint())
        
        self.alert_list.addItem(item)
        self.alert_list.setItemWidget(item, label)
        self.alert_list.scrollToBottom()
