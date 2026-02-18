from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QComboBox, 
                             QLabel, QGroupBox, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor
from src.core.nagios_manager import NagiosManager
from src.core.db_manager import DBManager

class NagiosTab(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager or DBManager()
        self.nagios_manager = NagiosManager(
            base_url=self.db_manager.get_setting("nagios_url") or "http://localhost/nagios/cgi-bin/status.json"
        )
        self.init_ui()
        
        # Auto-refresh timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(10000) # 10 seconds

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Controls
        controls_layout = QHBoxLayout()
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All Statuses", "OK", "WARNING", "CRITICAL"])
        self.filter_combo.currentTextChanged.connect(self.refresh_data)
        
        self.refresh_btn = QPushButton("Actualiser")
        self.refresh_btn.clicked.connect(self.refresh_data)
        
        controls_layout.addWidget(QLabel("Filter:"))
        controls_layout.addWidget(self.filter_combo)
        controls_layout.addStretch()
        controls_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(controls_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Host", "Service", "Status", "Last Check"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)

        # Status Label for Errors
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        # Initial Load
        self.refresh_data()

    def refresh_data(self):
        try:
            status_data = self.nagios_manager.get_status()
            
            if "error" in status_data:
                self.status_label.setText(f"Error: {status_data['error']}")
                self.status_label.setStyleSheet("color: #f38ba8;")
                return
            else:
                self.status_label.setText("Online")
                self.status_label.setStyleSheet("color: #a6e3a1;")

            services = status_data.get("services", [])
            
            # Filter
            filter_text = self.filter_combo.currentText()
            filtered_data = [d for d in services if filter_text == "All Statuses" or d["status"] == filter_text]

            self.table.setRowCount(len(filtered_data))
            
            for i, row_data in enumerate(filtered_data):
                self.table.setItem(i, 0, QTableWidgetItem(row_data.get("host", "")))
                self.table.setItem(i, 1, QTableWidgetItem(row_data.get("description", "")))
                
                status = row_data.get("status", "UNKNOWN")
                status_item = QTableWidgetItem(status)
                
                # Color coding
                if status == "OK":
                    status_item.setForeground(QColor("#a6e3a1"))
                elif status == "WARNING":
                    status_item.setForeground(QColor("#f9e2af"))
                elif status == "CRITICAL" or status == "DOWN":
                    status_item.setForeground(QColor("#f38ba8"))
                    
                self.table.setItem(i, 2, status_item)
                self.table.setItem(i, 3, QTableWidgetItem(row_data.get("last_check", "N/A")))

        except Exception as e:
            self.status_label.setText(f"Critical Error: {str(e)}")
            self.status_label.setStyleSheet("color: #f38ba8;")
