from PyQt5.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

class GraphWidget(QWidget):
    def __init__(self, title="Graph", x_label="", y_label="", color='b'):
        super().__init__()
        self.title = title
        self.x_label = x_label
        self.y_label = y_label
        self.color = color
        self.data_x = []
        self.data_y = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Matplotlib Figure
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.figure.patch.set_facecolor('none') # Transparent background
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color:transparent;")
        
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('none')
        self.ax.set_title(self.title, color='gray')
        self.ax.set_xlabel(self.x_label, color='gray')
        self.ax.set_ylabel(self.y_label, color='gray')
        self.ax.tick_params(axis='x', colors='gray')
        self.ax.tick_params(axis='y', colors='gray')
        
        # Initial empty plot
        self.line, = self.ax.plot([], [], color=self.color)
        
        layout.addWidget(self.canvas)

    def update_data(self, x, y):
        self.data_x = x
        self.data_y = y
        self.line.set_data(self.data_x, self.data_y)
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw()
