from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QComboBox, 
                             QLabel, QGroupBox, QMessageBox)
from PyQt5.QtCore import QTimer, Qt
from src.core.wireshark_manager import WiresharkManager
from src.core.db_manager import DBManager

class WiresharkTab(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager or DBManager()
        self.wireshark_manager = WiresharkManager()
        self.wireshark_manager.new_packet.connect(self.on_new_packet)
        self.wireshark_manager.capture_error.connect(self.on_capture_error)
        self.init_ui()
        self.capturing = False
        self.packet_count = 0
        self.load_config()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Controls
        controls_group = QGroupBox("Capture Settings")
        controls_layout = QHBoxLayout()
        
        self.interface_combo = QComboBox()
        self.interface_combo.addItems(self.wireshark_manager.get_interfaces())
        
        self.start_btn = QPushButton("Start Capture")
        self.start_btn.clicked.connect(self.toggle_capture)
        
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_packets)

        controls_layout.addWidget(QLabel("Interface:"))
        controls_layout.addWidget(self.interface_combo)
        controls_layout.addWidget(self.start_btn)
        controls_layout.addWidget(self.clear_btn)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)

        # Packet List
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["No.", "Source", "Destination", "Protocol", "Length"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)

    def load_config(self):
        saved_iface = self.db_manager.get_setting("interface")
        if saved_iface:
            index = self.interface_combo.findText(saved_iface)
            if index >= 0:
                self.interface_combo.setCurrentIndex(index)

    def save_config(self):
        self.db_manager.set_setting("interface", self.interface_combo.currentText())

    def toggle_capture(self):
        if not self.capturing:
            interface = self.interface_combo.currentText()
            if not interface:
                QMessageBox.warning(self, "Error", "No interface selected")
                return
                
            self.save_config()
            self.capturing = True
            self.start_btn.setText("Stop Capture")
            self.interface_combo.setEnabled(False)
            self.wireshark_manager.start_capture(interface)
        else:
            self.capturing = False
            self.start_btn.setText("Start Capture")
            self.interface_combo.setEnabled(True)
            self.wireshark_manager.stop_capture()

    def on_new_packet(self, packet):
        self.packet_count += 1
        row = self.table.rowCount()
        # Limit table rows to 100 for performance
        if row > 100:
            self.table.removeRow(0)
            row = 100
            
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(str(self.packet_count)))
        self.table.setItem(row, 1, QTableWidgetItem(packet.get("src", "")))
        self.table.setItem(row, 2, QTableWidgetItem(packet.get("dst", "")))
        self.table.setItem(row, 3, QTableWidgetItem(packet.get("protocol", "")))
        self.table.setItem(row, 4, QTableWidgetItem(str(packet.get("length", ""))))
        
        self.table.scrollToBottom()

    def on_capture_error(self, error):
        self.toggle_capture()
        QMessageBox.critical(self, "Capture Error", f"An error occurred: {error}")

    def clear_packets(self):
        self.table.setRowCount(0)
        self.packet_count = 0
