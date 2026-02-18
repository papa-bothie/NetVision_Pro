import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QListWidget, QListWidgetItem, QStackedWidget, 
                             QLabel, QFrame)
from PyQt5.QtGui import QIcon, QFont
from PyQt5.QtCore import Qt, QSize

from src.ui.tabs.dashboard_tab import DashboardTab
from src.ui.tabs.snmp_tab import SNMPTab
from src.ui.tabs.nagios_tab import NagiosTab
from src.ui.tabs.wireshark_tab import WiresharkTab
from src.ui.tabs.topology_tab import TopologyTab
from src.core.db_manager import DBManager
from src.ui.notification_manager import NotificationManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.notification_manager = NotificationManager()
        self.init_ui()
        self.load_theme()

    def init_ui(self):
        self.setWindowTitle("NetVision Pro")
        self.setGeometry(100, 100, 1280, 800)

        # Main Layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(250)
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # App Title / Logo Area
        title_label = QLabel("NetVision Pro")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(60)
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #89b4fa; background-color: #11111b;")
        sidebar_layout.addWidget(title_label)

        # Navigation Menu
        self.nav_list = QListWidget()
        self.nav_list.setIconSize(QSize(24, 24))
        self.nav_list.currentRowChanged.connect(self.switch_tab)
        
        items = [
            ("Dashboard", "dashboard"),
            ("SNMP Monitor", "server"),
            ("Nagios Alerts", "bell"),
            ("Wireshark Analysis", "activity"),
            ("Network Topology", "share-2")
        ]

        for name, icon_name in items:
            item = QListWidgetItem(name)
            # In a real app, load icons from resources. Using text for now if icons missing.
            # item.setIcon(QIcon(f"resources/icons/{icon_name}.svg")) 
            self.nav_list.addItem(item)

        sidebar_layout.addWidget(self.nav_list)
        
        # Theme Toggle (Simple button at bottom of sidebar)
        # For now, just a placeholder or could be added to nav
        
        main_layout.addWidget(self.sidebar)

        # Main Content Area
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(20, 20, 20, 20)

        # Header
        self.header_label = QLabel("Dashboard")
        self.header_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        content_layout.addWidget(self.header_label)

        # Stacked Widget for Tabs
        self.stacked_widget = QStackedWidget()
        
        self.dashboard_tab = DashboardTab(self.db_manager)
        self.snmp_tab = SNMPTab(self.db_manager)
        self.nagios_tab = NagiosTab(self.db_manager)
        self.wireshark_tab = WiresharkTab(self.db_manager)
        self.topology_tab = TopologyTab(self.db_manager)

        self.stacked_widget.addWidget(self.dashboard_tab)
        self.stacked_widget.addWidget(self.snmp_tab)
        self.stacked_widget.addWidget(self.nagios_tab)
        self.stacked_widget.addWidget(self.wireshark_tab)
        self.stacked_widget.addWidget(self.topology_tab)

        content_layout.addWidget(self.stacked_widget)
        
        main_layout.addWidget(content_area)

    def switch_tab(self, index):
        self.stacked_widget.setCurrentIndex(index)
        title = self.nav_list.item(index).text()
        self.header_label.setText(title)

    def load_theme(self):
        theme = self.db_manager.get_setting("theme") or "dark"
        self.set_theme(theme)

    def set_theme(self, theme_name):
        self.db_manager.set_setting("theme", theme_name)
        qss_file = f"src/ui/styles/{theme_name}.qss"
        try:
            with open(qss_file, "r") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print(f"Error: Theme {theme_name} not found")