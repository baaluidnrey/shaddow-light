
from PyQt6.QtCore import QDateTime, Qt, QTimer
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateTimeEdit,
        QDial, QDialog, QFileDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
        QProgressBar, QPushButton, QRadioButton, QScrollBar, QSizePolicy,
        QSlider, QSpinBox, QStyleFactory, QTableWidget, QTabWidget, QTextEdit,
        QVBoxLayout, QWidget, QDoubleSpinBox, QMainWindow)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from PIL import Image, ImageFilter, ImageOps

class ImageSelection(QWidget):
    def __init__(self, parent=None):
        super(ImageSelection, self).__init__(parent)

        button = QPushButton("Select image")
        self.label = QLabel("No image selected")
        self.img_contour = None  

        # --- layout ---
        layout = QHBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.label)
        self.setLayout(layout)

        # --- behavior ---
        button.clicked.connect(self.selectImage)

    def selectImage(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Open Image")
        self.label.setText(filename)
        self.updateContour(filename)

    def updateContour(self, file):
        # --- open the image and apply filters to get the contour ---
        img = Image.open(file)
        img_grey = ImageOps.grayscale(img)  # grayscale
        threshold = 200                     # binarization
        img_bin = img_grey.point(lambda p: p > threshold and 255)
        self.img_contour = img_bin.filter(ImageFilter.CONTOUR)


class ProjectionGraph(QWidget):
    def __init__(self):
        QWidget.__init__(self)

        # --- attributes ---
        self.figure = Figure(figsize=(5, 5))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.gca()

        # --- axis ---
        self.ax.set_aspect("equal")
        self.ax.set_title("Projection")
        self.ax.set_xlabel("[cm]")
        self.ax.set_ylabel("[cm]")
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)

        # --- plots ---
        self.contour_plot, = self.ax.plot([], [], color="black", label="contour")
        self.contour_x = []
        self.contour_y = []

        self.int_circle, = self.ax.plot([], [], color="red", label="internal circle")
        self.ext_circle, = self.ax.plot([], [], color="red", label="external circle")

        # --- layout ---
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

        
    def update(self):



        # self.force_plot.set_data(self.force_t, self.force_data)
        self.canvas.draw()



class Parameter(QWidget):
    def __init__(self, name, value, parent=None, minimum=0., maximum=1000.):
        super(Parameter, self).__init__(parent)

        label = QLabel(name)
        self._value = QDoubleSpinBox()
        self._value.setRange(minimum, maximum);
        self._value.setValue(value)

        layout = QHBoxLayout()
        layout.addWidget(label)
        layout.addWidget(self._value)
        self.setLayout(layout)

    def setValue(self, value):
        self._value.setValue(value)

    def value(self):
        return self._value.value()


class ShadowLightGUI(QDialog):
    def __init__(self, parent=None):
        super(ShadowLightGUI, self).__init__(parent)

        # --- parameters ---
        # image file
        self.img = ImageSelection()

        # configuration of the projected shadow
        self.projection_diameter = Parameter(name="Projection diameter [cm]", value=125)
        self.center_x = Parameter(name="Center x [cm]", value=62.5)
        self.center_y = Parameter(name="Center y [cm]", value=62.5)

        # dimensions of the lamp
        self.projector_diameter = Parameter(name="Projector diameter [cm]", value=8.5)
        self.h_min = Parameter(name="Starting height of projection cylinder [cm]", value=3.0)
        self.h_max = Parameter(name="Ending height of projection cylinder [cm]", value=8.0)     
        self.h_light = Parameter(name="Height of light source [cm]", value=6.0)      

        # --- groupbox(es) ---
        group_projection = QGroupBox("Projection")
        layout = QVBoxLayout()
        layout.addWidget(self.projection_diameter)
        layout.addWidget(self.center_x)
        layout.addWidget(self.center_y)
        group_projection.setLayout(layout)

        group_projector = QGroupBox("Projector")
        layout = QVBoxLayout()
        layout.addWidget(self.projector_diameter)
        layout.addWidget(self.h_min)
        layout.addWidget(self.h_max)
        layout.addWidget(self.h_light)
        group_projector.setLayout(layout)

        # --- graphs ---
        graph = ProjectionGraph()
        graph.update()

        # --- layout ---
        mainLayout = QHBoxLayout()
        groupLayout = QVBoxLayout()
        groupLayout.addWidget(self.img)
        groupLayout.addWidget(group_projection)
        groupLayout.addWidget(group_projector)
        mainLayout.addLayout(groupLayout)
        mainLayout.addWidget(graph)
        self.setLayout(mainLayout)
        self.setWindowTitle("Shadow Light Silhouette Generator")


if __name__ == '__main__':

    import sys
    app = QApplication(sys.argv)
    gui = ShadowLightGUI()
    gui.show()
    sys.exit(app.exec())