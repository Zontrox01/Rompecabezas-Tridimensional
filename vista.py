"""Widgets 3D: inspector de una pieza y tablero de montaje."""
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QToolTip
from OpenGL.GL import *
import render
from camara import Camara, rayo_caja, rayo_anillo
from flechas import flechas_visibles, flechas_mover, flechas_vertices
from seleccion import elegir_objeto, elegir_zona
from giros import eje_en

ESPERA_AYUDA_MS = 3000                     # tiempo con el raton quieto para que salga la etiqueta de ayuda
ESCALA_ZONA = 1.4                          # las zonas calientes (sin dibujar) de la ventana de pieza son algo mas grandes que las flechas

class Vista3D(QOpenGLWidget):
    clic = Signal(float, float, int)       # x, y, boton (1 izquierdo, 2 derecho)
    reposo = Signal(object)                # el raton lleva 3 s quieto sobre la vista: posicion global del cursor
    def __init__(self, camara, parent=None):
        super().__init__(parent)
        self.cam = camara
        self.alambre = False               # False: piezas solidas; True: piezas en wireframe
        self._ult = None
        self._mov = 0.0
        self.setMinimumSize(260, 260)
        self.setMouseTracking(True)
        self._espera = QTimer(self); self._espera.setSingleShot(True); self._espera.setInterval(ESPERA_AYUDA_MS)
        self._espera.timeout.connect(self._al_reposo)
    def _al_reposo(self):
        if self._ult is None and self.underMouse():
            self.reposo.emit(QCursor.pos())
    def initializeGL(self):
        render.iniciar()
    def paintGL(self):
        dpr = self.devicePixelRatioF()
        glViewport(0, 0, int(self.width() * dpr), int(self.height() * dpr))
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        render.preparar_camara(self.cam, self.width(), self.height())
        self.dibujar()
        render.dibujar_gizmo(self.cam, self.width(), self.height(), dpr)
        self.superponer(dpr)
    def dibujar(self):
        pass
    def superponer(self, dpr):
        """Elementos 2D que se dibujan encima de la escena (por defecto, ninguno)."""
        pass
    def enterEvent(self, e):
        self._espera.start(); super().enterEvent(e)
    def leaveEvent(self, e):
        self._espera.stop(); QToolTip.hideText(); super().leaveEvent(e)
    def mousePressEvent(self, e):
        QToolTip.hideText(); self._espera.stop()
        self._ult = e.position(); self._mov = 0.0
    def clicable_en(self, x, y):
        """True si en (x, y) hay algo que responde a un clic (las subclases lo redefinen): se muestra el cursor de mano."""
        return False
    def mouseMoveEvent(self, e):
        QToolTip.hideText(); self._espera.start()          # cada movimiento reinicia la espera de la ayuda
        if self._ult is None:
            self.setCursor(Qt.PointingHandCursor if self.clicable_en(e.position().x(), e.position().y()) else Qt.ArrowCursor)
            return
        p = e.position()
        dx, dy = p.x() - self._ult.x(), p.y() - self._ult.y()
        self._mov += abs(dx) + abs(dy)
        if e.buttons() & Qt.LeftButton:
            self.cam.orbitar(dx, dy); self.update()
        self._ult = p
    def mouseReleaseEvent(self, e):
        if self._ult is not None and self._mov < 5:
            self.clic.emit(e.position().x(), e.position().y(), 1 if e.button() == Qt.LeftButton else 2)
        self._ult = None
        self._espera.start()
    def wheelEvent(self, e):
        QToolTip.hideText(); self._espera.start()
        self.cam.acercar(e.angleDelta().y() / 120.0); self.update()

class VistaPieza(Vista3D):
    def __init__(self, parent=None):
        super().__init__(Camara((0, 0, 0), 4.2, 35, 25), parent)
        self.pieza = None
        self.ori = 0
    def dibujar(self):
        render.dibujar_ejes()
        if self.pieza is not None:
            render.dibujar_pieza(self.pieza, self.ori, alambre=self.alambre)
    def objeto_en(self, mx, my):
        """Zona caliente (sin dibujar) bajo el raton: ('flecha', eje, sentido) en las caras, ('vertice', (sx, sy, sz)) o None.
        Son las mismas zonas que las flechas de giro y las de vertice del tablero, algo mas grandes."""
        if self.pieza is None:
            return None
        o, d = self.cam.rayo(mx, my, self.width(), self.height())
        ojo = self.cam.posicion(); caras, verts = [], []
        for fl in flechas_visibles(ojo, (0, 0, 0), ESCALA_ZONA):
            t = rayo_caja(o, d, fl['min'], fl['max'])
            if t is not None: caras.append((t, ('flecha', fl['eje'], fl['sentido'])))
        for fv in flechas_vertices(ojo, (0, 0, 0), 1.1, dist=0.93):
            t = rayo_anillo(o, d, fv['c'], fv['a'], fv['r'], 0.12)       # zona en forma de anillo: no tapa el centro de la pieza
            if t is not None: verts.append((t, ('vertice', fv['v'])))
        z = elegir_zona(caras, verts)          # las zonas de las caras ganan a las de vertice si estan casi a la misma profundidad
        return z[1] if z else None
    def clicable_en(self, x, y):
        return self.objeto_en(x, y) is not None

class VistaTablero(Vista3D):
    girar = Signal(int)                       # se ha pulsado un icono de giro del bloque (0=X, 1=Y, 2=Z)
    def __init__(self, tablero, parent=None):
        super().__init__(Camara((0, 0, 0), 13.0, 35, 28), parent)
        self.tablero = tablero
        self.fantasmas = []                   # [(celda, ok)]
        self.flotante = None                  # dict(celda, pieza, ori, estado) o None
        self.solucion = None                  # dict(dims, piezas=[(id, celda, ori)]) para mostrar la solucion
        self.mostrar_vertices = False         # flechas circulares de giro desde los vertices de la pieza flotante
    def giros_activos(self):
        return bool(self.tablero.celdas) and not self.solucion
    def objeto_ayuda(self, x, y):
        """Objeto para la ayuda contextual: los iconos de giro del bloque (aunque esten apagados) o lo que haya bajo el raton."""
        eje = eje_en(x, y)
        if eje is not None and not self.solucion:
            return ('giro_bloque', eje, self.giros_activos())
        return self.objeto_en(x, y)
    def clicable_en(self, x, y):
        if self._clic_en_iconos(x, y) is not None:
            return True
        obj = self.objeto_en(x, y)
        return bool(obj) and (obj[0] in ('flecha', 'mover', 'vertice') or (obj[0] == 'fantasma' and obj[2]))
    def _clic_en_iconos(self, x, y):
        """Eje del icono de giro pulsado en (x, y), o None (los iconos solo responden si hay piezas colocadas)."""
        return eje_en(x, y) if self.giros_activos() else None
    def superponer(self, dpr):
        render.dibujar_giros_bloque(self.width(), self.height(), dpr, self.giros_activos())
    def mouseReleaseEvent(self, e):
        if self._ult is not None and self._mov < 5 and e.button() == Qt.LeftButton:
            eje = self._clic_en_iconos(e.position().x(), e.position().y())
            if eje is not None:
                self._ult = None; self._espera.start(); self.girar.emit(eje)
                return
        super().mouseReleaseEvent(e)
    def _pos(self, c):
        m = (self.tablero.n - 1) / 2.0
        return (c[0] - m, c[1] - m, c[2] - m)
    def dibujar(self):
        render.dibujar_suelo(self.tablero.n)
        if self.solucion:                     # modo solucion: cubos separados una celda y con su numero en cada cara
            dims = self.solucion['dims']
            for pid, c, ri in self.solucion['piezas']:
                glPushMatrix(); glTranslatef(*(2 * c[i] - (dims[i] - 1) for i in range(3)))
                pz = self.tablero.piezas[pid]
                render.dibujar_pieza(pz, ri, numero=pz.numero_txt, alambre=self.alambre)
                glPopMatrix()
            return
        for c, (pid, ri) in self.tablero.celdas.items():
            glPushMatrix(); glTranslatef(*self._pos(c))
            render.dibujar_pieza(self.tablero.piezas[pid], ri, alambre=self.alambre)
            glPopMatrix()
        f = self.flotante
        if f:
            glPushMatrix(); glTranslatef(*self._pos(f['celda']))
            render.dibujar_pieza(f['pieza'], f['ori'], alambre=self.alambre); render.dibujar_marco(f['estado'])
            glPopMatrix()
            # las flechas se dibujan siempre solidas
            for fl in flechas_visibles(self.cam.posicion(), self._pos(f['celda'])):
                render.dibujar_flecha(fl)
            for fm in flechas_mover(self._pos(f['celda'])):
                t = tuple(f['celda'][i] + fm['d'][i] for i in range(3))
                render.dibujar_flecha_mover(fm, self.tablero.dentro(t) and t not in self.tablero.celdas)
            if self.mostrar_vertices:
                for fv in flechas_vertices(self.cam.posicion(), self._pos(f['celda'])):
                    render.dibujar_flecha_vertice(fv)
        for c, ok in self.fantasmas:
            if f and c == f['celda']:
                continue
            glPushMatrix(); glTranslatef(*self._pos(c))
            render.dibujar_fantasma(ok)
            glPopMatrix()
    def objeto_en(self, mx, my, solo_piezas=False):
        """Que hay bajo el puntero: ('flecha', eje, sentido), ('mover', direccion), ('vertice', signos), ('flotante', celda), ('pieza', celda)
        o ('fantasma', celda, ok). Las flechas tienen prioridad sobre las celdas fantasma (si no, al pulsar una flecha que
        apunta a una celda verde se colocaria la pieza sin querer). Con solo_piezas=True se ignoran flechas y celdas fantasma,
        para poder retirar piezas aunque haya una seleccionada."""
        if self.solucion:
            return None
        o, d = self.cam.rayo(mx, my, self.width(), self.height())
        flechas, vert, otros, fantasmas = [], [], [], []
        def probar(lista, cmin, cmax, dato):
            t = rayo_caja(o, d, cmin, cmax)
            if t is not None:
                lista.append((t, dato))
        def celda(lista, c, dato):
            p = self._pos(c)
            probar(lista, [p[i] - 0.5 for i in range(3)], [p[i] + 0.5 for i in range(3)], dato)
        for c in self.tablero.celdas:
            celda(otros, c, ('pieza', c))
        f = self.flotante
        if f:
            celda(otros, f['celda'], ('flotante', f['celda']))
            if not solo_piezas:
                for fl in flechas_visibles(self.cam.posicion(), self._pos(f['celda'])):
                    probar(flechas, fl['min'], fl['max'], ('flecha', fl['eje'], fl['sentido']))
                for fm in flechas_mover(self._pos(f['celda'])):
                    probar(flechas, fm['min'], fm['max'], ('mover', fm['d']))
                if self.mostrar_vertices:
                    for fv in flechas_vertices(self.cam.posicion(), self._pos(f['celda'])):
                        t = rayo_anillo(o, d, fv['c'], fv['a'], fv['r'], 0.08)     # solo responde donde se dibuja el arco
                        if t is not None:
                            vert.append((t, ('vertice', fv['v'])))
        if not solo_piezas:
            for c, ok in self.fantasmas:
                if not (f and c == f['celda']):
                    celda(fantasmas, c, ('fantasma', c, ok))
        z = elegir_zona(flechas, vert)
        return elegir_objeto([z] if z else [], otros, fantasmas)
