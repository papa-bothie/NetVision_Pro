from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt

class SummaryWidget(QWidget):
    def __init__(self, title, value, icon_name=None, color="#007bff"):
        super().__init__()
        self.title = title
        self.value = value
        self.color = color
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Card styling
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {self.color}20; /* 20% opacity */
                border-radius: 8px;
                border: 1px solid {self.color}40;
            }}
            QLabel {{
                background-color: transparent;
                border: none;
            }}
        """)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setStyleSheet(f"color: {self.color}; font-size: 14px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # Value
        self.value_label = QLabel(str(self.value))
        self.value_label.setStyleSheet(f"color: {self.color}; font-size: 24px; font-weight: bold;")
        layout.addWidget(self.value_label)
        
    def update_value(self, new_value):
        self.value_label.setText(str(new_value))
