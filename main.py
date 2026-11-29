"""Rompecabezas tridimensional: arranque."""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QSurfaceFormat

def main():
    fmt = QSurfaceFormat(); fmt.setDepthBufferSize(24); fmt.setSamples(4)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv)
    from ventana import Ventana
    w = Ventana(); w.resize(1500, 820); w.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
