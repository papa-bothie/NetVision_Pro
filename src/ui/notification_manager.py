from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QObject

class NotificationManager(QObject):
    def __init__(self, app_icon=None):
        super().__init__()
        self.tray_icon = QSystemTrayIcon(self)
        if app_icon:
            self.tray_icon.setIcon(app_icon)
        else:
            # Create a simple default icon (e.g., a standard style icon)
            from PyQt5.QtWidgets import QApplication
            self.tray_icon.setIcon(QApplication.style().standardIcon(65)) # SP_ComputerIcon
            
        self.tray_icon.setVisible(True)
        
        # Menu
        menu = QMenu()
        quit_action = QAction("Quitter", self)
        quit_action.triggered.connect(lambda: exit(0))
        menu.addAction(quit_action)
        self.tray_icon.setContextMenu(menu)

    def show_notification(self, title, message, icon=QSystemTrayIcon.Information):
        self.tray_icon.showMessage(title, message, icon, 3000)
