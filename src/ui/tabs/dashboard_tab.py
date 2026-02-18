from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton, QSpacerItem, QSizePolicy
from PyQt5.QtCore import QTimer, QThread, pyqtSignal
import random

from src.ui.widgets.summary_widget import SummaryWidget
from src.ui.widgets.graph_widget import GraphWidget
from src.ui.widgets.alert_widget import AlertWidget
from src.core.snmp_manager import SNMPManager
from src.core.nagios_manager import NagiosManager
from src.core.db_manager import DBManager

class DashboardSNMPWorker(QThread):
    finished = pyqtSignal(list)

    def __init__(self, manager, ip, community):
        super().__init__()
        self.manager = manager
        self.ip = ip
        self.community = community

    def run(self):
        try:
            interfaces = self.manager.get_interfaces(self.ip, self.community)
            self.finished.emit(interfaces)
        except Exception:
            self.finished.emit([])

class DashboardTab(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager or DBManager()
        self.snmp_manager = SNMPManager()
        self.nagios_manager = NagiosManager(
            base_url=self.db_manager.get_setting("nagios_url") or "http://localhost/nagios/cgi-bin/status.json"
        )
        self.init_ui()
        
        # Timer for polling updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_dashboard)
        self.timer.start(10000) # 10 seconds
        
        self.snmp_worker = None

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Top Row: Summary Widgets
        summary_layout = QHBoxLayout()
        
        self.cpu_widget = SummaryWidget("CPU Load", "-", color="#89b4fa")
        self.ram_widget = SummaryWidget("RAM Usage", "-", color="#a6e3a1")
        self.net_widget = SummaryWidget("Active Ifaces", "-", color="#f9e2af")
        self.alert_count_widget = SummaryWidget("Crit. Alerts", "-", color="#f38ba8")
        
        summary_layout.addWidget(self.cpu_widget)
        summary_layout.addWidget(self.ram_widget)
        summary_layout.addWidget(self.net_widget)
        summary_layout.addWidget(self.alert_count_widget)
        
        layout.addLayout(summary_layout)
        
        # Middle Row: Graphs and Alerts
        middle_layout = QHBoxLayout()
        
        # Traffic Graph
        self.traffic_graph = GraphWidget("System Activity", "Time", "Val", color="#89b4fa")
        middle_layout.addWidget(self.traffic_graph, stretch=2)
        
        # Recent Alerts
        self.alert_widget = AlertWidget()
        middle_layout.addWidget(self.alert_widget, stretch=1)
        
        layout.addLayout(middle_layout)
        
        # Bottom Row: Actions
        actions_layout = QHBoxLayout()
        actions_layout.addStretch()
        
        self.refresh_btn = QPushButton("Actualiser")
        self.refresh_btn.clicked.connect(self.update_dashboard)
        actions_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(actions_layout)
        
        # Init data for graph
        self.graph_data_x = list(range(20))
        self.graph_data_y = [0] * 20

    def update_dashboard(self):
        # Fetch data from managers
        ip = self.db_manager.get_setting("snmp_ip") or "127.0.0.1"
        community = self.db_manager.get_setting("snmp_community") or "public"
        
        # SNMP Polling (Async)
        if self.snmp_worker and self.snmp_worker.isRunning():
            return # Don't start another one if it's still running
            
        self.snmp_worker = DashboardSNMPWorker(self.snmp_manager, ip, community)
        self.snmp_worker.finished.connect(self.on_snmp_finished)
        self.snmp_worker.start()
        
        # Nagios Polling
        nagios_data = self.nagios_manager.get_status()
        if "error" not in nagios_data:
            crit_count = sum(1 for s in nagios_data.get("services", []) if s["status"] in ["CRITICAL", "DOWN"])
            self.alert_count_widget.update_value(str(crit_count))
            
            # Update alerts list
            for s in nagios_data.get("services", []):
                if s["status"] in ["CRITICAL", "WARNING"]:
                    self.alert_widget.add_alert(f"{s['host']}: {s['description']}", s["status"])

        # Simulated values for CPU/RAM
        cpu = random.randint(5, 50)
        self.cpu_widget.update_value(f"{cpu}%")
        self.ram_widget.update_value(f"{random.randint(20, 80)}%")
        
        # Update Graph with CPU rate
        self.graph_data_y.pop(0)
        self.graph_data_y.append(cpu)
        self.traffic_graph.update_data(self.graph_data_x, self.graph_data_y)

    def on_snmp_finished(self, interfaces):
        active_count = sum(1 for iface in interfaces if iface.get("oper", "").lower() == "up")
        self.net_widget.update_value(str(active_count))
