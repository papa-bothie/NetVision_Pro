from PyQt5.QtWidgets import QGraphicsItem
from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QBrush, QPen, QColor, QPainter

class NetworkNodeWidget(QGraphicsItem):
    def __init__(self, x, y, name, node_type="router"):
        super().__init__()
        self.name = name
        self.node_type = node_type
        self.status = "OK"
        self.setPos(x, y)
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        
        # Colors
        self.colors = {
            "OK": QColor("#a6e3a1"),      # Green
            "WARNING": QColor("#f9e2af"), # Yellow
            "CRITICAL": QColor("#f38ba8") # Red
        }

    def boundingRect(self):
        return QRectF(-30, -30, 60, 60)

    def paint(self, painter, option, widget):
        # Draw Circle
        painter.setBrush(QBrush(self.colors.get(self.status, QColor("#cdd6f4"))))
        painter.setPen(QPen(Qt.black, 2))
        painter.drawEllipse(-25, -25, 50, 50)
        
        # Draw Text
        painter.setPen(QPen(Qt.white))
        painter.drawText(QRectF(-40, 30, 80, 20), Qt.AlignCenter, self.name)
        
        # Draw Icon (Placeholder text for now)
        painter.setPen(QPen(Qt.black))
        icon_text = "R" if self.node_type == "router" else "S" if self.node_type == "switch" else "PC"
        painter.drawText(QRectF(-10, -10, 20, 20), Qt.AlignCenter, icon_text)

    def set_status(self, status):
        if status in self.colors:
            self.status = status
            self.update()
