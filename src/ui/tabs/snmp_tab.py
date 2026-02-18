from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QGroupBox, QGridLayout, QMessageBox,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import QTimer, QThread, pyqtSignal
from src.core.snmp_manager import SNMPManager
from src.core.db_manager import DBManager

class SNMPWorker(QThread):
    finished = pyqtSignal(dict)
    interfaces_finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, manager, ip, community, task="info"):
        super().__init__()
        self.manager = manager
        self.ip = ip
        self.community = community
        self.task = task

    def run(self):
        try:
            if self.task == "info":
                result = self.manager.get_system_info(self.ip, self.community)
                self.finished.emit(result)
            elif self.task == "interfaces":
                result = self.manager.get_interfaces(self.ip, self.community)
                self.interfaces_finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class SNMPTab(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager or DBManager()
        self.snmp_manager = SNMPManager()
        self.init_ui()
        self.monitoring = False
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_stats)
        self.load_config()
        self.worker = None

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Controls
        controls_group = QGroupBox("Configuration")
        controls_layout = QHBoxLayout()
        
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("IP Address")
        
        self.community_input = QLineEdit()
        self.community_input.setPlaceholderText("Community String")
        
        self.scan_btn = QPushButton("Scanner / Monitor")
        self.scan_btn.clicked.connect(self.toggle_monitoring)
        
        controls_layout.addWidget(QLabel("IP:"))
        controls_layout.addWidget(self.ip_input)
        controls_layout.addWidget(QLabel("Community:"))
        controls_layout.addWidget(self.community_input)
        controls_layout.addWidget(QLabel("   ")) # Spacer
        controls_layout.addWidget(self.scan_btn)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)

        # System Info
        info_group = QGroupBox("System Information")
        info_layout = QGridLayout()
        
        self.sys_descr_label = QLabel("-")
        self.sys_uptime_label = QLabel("-")
        self.sys_name_label = QLabel("-")
        
        info_layout.addWidget(QLabel("Name:"), 0, 0)
        info_layout.addWidget(self.sys_name_label, 0, 1)
        info_layout.addWidget(QLabel("Uptime:"), 1, 0)
        info_layout.addWidget(self.sys_uptime_label, 1, 1)
        info_layout.addWidget(QLabel("Description:"), 2, 0)
        info_layout.addWidget(self.sys_descr_label, 2, 1)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # Interfaces Table
        self.if_table = QTableWidget()
        self.if_table.setColumnCount(3)
        self.if_table.setHorizontalHeaderLabels(["Interface", "Admin Status", "Oper Status"])
        self.if_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.if_table)

    def load_config(self):
        ip = self.db_manager.get_setting("snmp_ip") or "127.0.0.1"
        community = self.db_manager.get_setting("snmp_community") or "public"
        self.ip_input.setText(ip)
        self.community_input.setText(community)

    def save_config(self):
        self.db_manager.set_setting("snmp_ip", self.ip_input.text())
        self.db_manager.set_setting("snmp_community", self.community_input.text())

    def toggle_monitoring(self):
        if not self.monitoring:
            self.save_config()
            self.monitoring = True
            self.scan_btn.setText("Stop Monitoring")
            self.ip_input.setEnabled(False)
            self.community_input.setEnabled(False)
            self.timer.start(5000) # 5 seconds for SNMP poll
            self.fetch_system_info() 
        else:
            self.monitoring = False
            self.scan_btn.setText("Scanner / Monitor")
            self.ip_input.setEnabled(True)
            self.community_input.setEnabled(True)
            self.timer.stop()

    def fetch_system_info(self):
        ip = self.ip_input.text()
        community = self.community_input.text()
        
        self.info_worker = SNMPWorker(self.snmp_manager, ip, community, "info")
        self.info_worker.finished.connect(self.on_info_received)
        self.info_worker.error.connect(self.on_snmp_error)
        self.info_worker.start()

    def on_info_received(self, info):
        if "error" in info:
            self.on_snmp_error(info["error"])
            return
            
        self.sys_name_label.setText(info.get("sysName", "Unknown"))
        self.sys_uptime_label.setText(info.get("sysUpTime", "Unknown"))
        self.sys_descr_label.setText(info.get("sysDescr", "Unknown"))
        
        # Once info is received, trigger initial update for stats if monitoring is still on
        if self.monitoring:
            self.update_stats()

    def on_snmp_error(self, err_msg):
        QMessageBox.warning(self, "SNMP Error", f"Failed: {err_msg}")
        if self.monitoring:
            self.toggle_monitoring()

    def update_stats(self):
        if not self.monitoring:
            return
            
        ip = self.ip_input.text()
        community = self.community_input.text()
        
        self.stats_worker = SNMPWorker(self.snmp_manager, ip, community, "interfaces")
        self.stats_worker.interfaces_finished.connect(self.on_interfaces_received)
        self.stats_worker.start()

    def on_interfaces_received(self, interfaces):
        self.if_table.setRowCount(len(interfaces))
        for i, iface in enumerate(interfaces):
            self.if_table.setItem(i, 0, QTableWidgetItem(iface["name"]))
            self.if_table.setItem(i, 1, QTableWidgetItem(iface["admin"]))
            self.if_table.setItem(i, 2, QTableWidgetItem(iface["oper"]))
