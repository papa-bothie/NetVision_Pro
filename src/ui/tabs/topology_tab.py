from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGraphicsView, QGraphicsScene, 
                             QGraphicsLineItem, QHBoxLayout, QPushButton, QSlider)
from PyQt5.QtCore import Qt, QPointF
from PyQt5.QtGui import QPen, QColor, QPainter
from src.ui.widgets.network_node_widget import NetworkNodeWidget

class TopologyTab(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Controls
        controls_layout = QHBoxLayout()
        
        self.zoom_slider = QSlider(Qt.Horizontal)
        self.zoom_slider.setRange(50, 200)
        self.zoom_slider.setValue(100)
        self.zoom_slider.valueChanged.connect(self.zoom_view)
        
        self.refresh_btn = QPushButton("Refresh Topology")
        self.refresh_btn.clicked.connect(self.load_topology)
        
        controls_layout.addWidget(self.refresh_btn)
        controls_layout.addStretch()
        controls_layout.addWidget(self.zoom_slider)
        
        layout.addLayout(controls_layout)

        # Graphics View
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, 800, 600)
        
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setDragMode(QGraphicsView.ScrollHandDrag)
        
        layout.addWidget(self.view)
        
        # Load initial topology
        self.load_topology()

    def load_topology(self):
        self.scene.clear()
        
        # Mock Topology Data
        nodes_data = [
            {"id": "router1", "type": "router", "x": 400, "y": 100, "name": "Core Router"},
            {"id": "switch1", "type": "switch", "x": 200, "y": 300, "name": "Switch A"},
            {"id": "switch2", "type": "switch", "x": 600, "y": 300, "name": "Switch B"},
            {"id": "pc1", "type": "pc", "x": 100, "y": 500, "name": "PC 1"},
            {"id": "pc2", "type": "pc", "x": 300, "y": 500, "name": "PC 2"},
            {"id": "server1", "type": "server", "x": 600, "y": 500, "name": "Web Server"},
        ]
        
        links_data = [
            ("router1", "switch1"),
            ("router1", "switch2"),
            ("switch1", "pc1"),
            ("switch1", "pc2"),
            ("switch2", "server1"),
        ]
        
        # Create Nodes
        self.nodes = {}
        for node in nodes_data:
            item = NetworkNodeWidget(node["x"], node["y"], node["name"], node["type"])
            self.scene.addItem(item)
            self.nodes[node["id"]] = item
            
        # Create Links
        for src_id, dst_id in links_data:
            if src_id in self.nodes and dst_id in self.nodes:
                src_item = self.nodes[src_id]
                dst_item = self.nodes[dst_id]
                
                line = QGraphicsLineItem(src_item.pos().x(), src_item.pos().y(), 
                                         dst_item.pos().x(), dst_item.pos().y())
                line.setPen(QPen(QColor("#585b70"), 2))
                self.scene.addItem(line)
                # Ensure lines are behind nodes
                line.setZValue(-1)

    def zoom_view(self, value):
        scale = value / 100.0
        self.view.resetTransform()
        self.view.scale(scale, scale)
