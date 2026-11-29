"""Widgets del disenador de piezas: la vista 3D de la pieza (comparte el codigo de la ventana «Pieza seleccionada» del juego)
y los dibujos tecnicos en alambre."""
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from PySide6.QtCore import Qt, QPointF, QRectF
from OpenGL.GL import *
import render
import planos
from modelo import ROTS
from vista import VistaPieza

class VistaDiseno3D(VistaPieza):
    """Igual que la ventana «Pieza seleccionada» del juego (girar la vista, zoom, zonas calientes de caras y vertices, ejes),
    pero dibuja la malla real de la pieza con las medidas del diseno."""
    def __init__(self, diseno, parent=None):
        super().__init__(parent)
        self.diseno = diseno
        self.pieza = diseno.pieza           # activa las zonas calientes de VistaPieza
        self._lista = None
        self._clave = None
    def dibujar(self):
        render.dibujar_ejes()
        mv = self.diseno.malla_vista()
        if mv is None:                      # medidas no validas: no se dibuja nada
            return
        self.alambre = self.diseno.alambre
        self.ori = self.diseno.ori
        clave = (id(mv), self.alambre)
        if clave != self._clave:            # la malla se compila una sola vez mientras no cambien las medidas ni el modo
            if self._lista is not None:
                glDeleteLists(self._lista, 1)
            self._lista = glGenLists(1)
            glNewList(self._lista, GL_COMPILE)
            render.dibujar_malla(mv, self.alambre, render.COLORES[self.pieza.tipo])
            glEndList()
            self._clave = clave
        glPushMatrix()
        glMultMatrixf(render.matriz_rotacion(ROTS[self.diseno.ori]))
        glCallList(self._lista)
        glPopMatrix()

class VistaPlanos(QWidget):
    """Dibujo tecnico en alambre (lista de primitivas de planos.py) ajustado al tamano de la ventana."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.prims = []
        self.setMinimumSize(280, 190)
    def poner(self, prims):
        self.prims = prims
        self.update()
    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor('#14161c'))
        if not self.prims:
            return
        esc, ox, oy = planos.ajuste(self.prims, self.width(), self.height(), 12)
        X = lambda v: ox + v * esc
        Y = lambda v: oy + v * esc
        for q in self.prims:
            e = q[-1]; pen = QPen(QColor(planos.COLOR[e])); pen.setWidthF(1.4)
            if e == 'eje':
                pen.setStyle(Qt.DashLine)
            p.setPen(pen)
            if q[0] == 'l':
                p.drawLine(QPointF(X(q[1]), Y(q[2])), QPointF(X(q[3]), Y(q[4])))
            elif q[0] == 'r':
                p.drawRect(QRectF(X(q[1]), Y(q[2]), q[3] * esc, q[4] * esc))
            elif q[0] == 'c':
                p.drawEllipse(QPointF(X(q[1]), Y(q[2])), q[3] * esc, q[3] * esc)
            else:
                f = QFont(); f.setPixelSize(int(q[5])); p.setFont(f)
                w = p.fontMetrics().horizontalAdvance(q[3])
                dx = {'i': 0, 'm': -w / 2, 'd': -w}[q[4]]
                p.drawText(QPointF(X(q[1]) + dx, Y(q[2])), q[3])
        p.end()
