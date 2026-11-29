"""Simulacion de PySide6 y OpenGL para probar el codigo de las ventanas sin pantalla (ver test_interfaz.py y test_interfaz_diseno.py).

Los widgets que no importan son un Dummy que acepta cualquier llamada; los que se necesitan para comprobar resultados
(etiquetas, botones, acciones del menu, cuadros de numero, casillas, dialogos de archivos y avisos) son clases sencillas que recuerdan lo que se les hace."""
import re, sys, types

class _Meta(type):
    def __getattr__(cls, name):
        if name.startswith('__'): raise AttributeError(name)
        return Dummy()
class Dummy(metaclass=_Meta):
    def __init__(self, *a, **k): pass
    def __call__(self, *a, **k): return Dummy()
    def __getattr__(self, name):
        if name.startswith('__'): raise AttributeError(name)
        return Dummy()
    def __invert__(self): return Dummy()
    def __and__(self, o): return Dummy()
    def __rand__(self, o): return Dummy()
    def __or__(self, o): return Dummy()
    def __ror__(self, o): return Dummy()
    def __sub__(self, o): return Dummy()
    def __add__(self, o): return Dummy()
    def __ge__(self, o): return True
    def __iter__(self): return iter(())
    def closeEvent(self, e): pass          # para los super().closeEvent(e) de las ventanas

class _Senal:
    def __init__(self): self.fns = []
    def connect(self, fn): self.fns.append(fn)
class Etiqueta(Dummy):
    def __init__(self, texto='', *a, **k): self.t = texto
    def setText(self, t): self.t = t
    def text(self): return self.t
class Boton(Dummy):
    def __init__(self, texto='', *a, **k): self.t = texto; self.on = True; self.clicked = _Senal()
    def setEnabled(self, v): self.on = bool(v)
class Accion(Dummy):
    def __init__(self, texto='', *a, **k): self.t = texto; self.atajo = None; self.triggered = _Senal(); self.marcada = False
    def setText(self, t): self.t = t
    def text(self): return self.t
    def setShortcut(self, s): self.atajo = s
    def setChecked(self, v): self.marcada = bool(v)
    def isChecked(self): return self.marcada
class Atajo(Dummy):
    def __init__(self, secuencia, *a, **k): self.secuencia = secuencia; self.activated = _Senal()
class Secuencia(Dummy):
    def __init__(self, s='', *a, **k): self.s = s
    def __str__(self): return str(self.s)

class Numero(Dummy):
    """QSpinBox / QDoubleSpinBox: guarda el valor y avisa a valueChanged como el original (salvo con las señales bloqueadas)."""
    def __init__(self, *a, **k):
        self._v = 0; self._bloq = False; self.valueChanged = _Senal(); self.on = True
    def setValue(self, v):
        cambia = v != self._v; self._v = v
        if cambia and not self._bloq:
            for f in self.valueChanged.fns: f(v)
    def value(self): return self._v
    def blockSignals(self, b): ant = self._bloq; self._bloq = bool(b); return ant
    def setEnabled(self, v): self.on = bool(v)
class Casilla(Dummy):
    def __init__(self, *a, **k): self._m = False; self._bloq = False; self.toggled = _Senal()
    def setChecked(self, v):
        cambia = bool(v) != self._m; self._m = bool(v)
        if cambia and not self._bloq:
            for f in self.toggled.fns: f(self._m)
    def isChecked(self): return self._m
    def blockSignals(self, b): ant = self._bloq; self._bloq = bool(b); return ant
class Aviso(Dummy):
    pregunta = 'SI'; Yes = 'SI'; No = 'NO'; ultimo = None; acerca = None; preguntas = []
    @staticmethod
    def question(*a, **k): Aviso.preguntas.append(a[1:]); return Aviso.pregunta
    @staticmethod
    def information(*a, **k): Aviso.ultimo = a[1:]
    @staticmethod
    def warning(*a, **k): Aviso.ultimo = a[1:]
    @staticmethod
    def about(*a, **k): Aviso.acerca = a[1:]
class Dialogo(Dummy):
    """QFileDialog: devuelve lo que la prueba haya dejado preparado."""
    guardar = ''; abrir = ''; carpeta = ''
    @staticmethod
    def getSaveFileName(*a, **k): return Dialogo.guardar, ''
    @staticmethod
    def getOpenFileName(*a, **k): return Dialogo.abrir, ''
    @staticmethod
    def getExistingDirectory(*a, **k): return Dialogo.carpeta
class Escritorio(Dummy):
    """QDesktopServices: recuerda las direcciones que se abririan en el navegador o el explorador."""
    abiertos = []; resultado = True
    @staticmethod
    def openUrl(u): Escritorio.abiertos.append(u); return Escritorio.resultado
class Url(Dummy):
    @staticmethod
    def fromLocalFile(p): return p
class Tooltip(Dummy):
    mostrados = []
    @staticmethod
    def showText(pos, texto, *a): Tooltip.mostrados.append(texto)
    @staticmethod
    def hideText(): pass
class Aplicacion(Dummy):
    cursores = []
    @staticmethod
    def setOverrideCursor(c): Aplicacion.cursores.append('espera')
    @staticmethod
    def restoreOverrideCursor(): Aplicacion.cursores.append('normal')
class Punto:
    def __init__(self, x, y): self._x, self._y = x, y
    def x(self): return self._x
    def y(self): return self._y

def _modulo(nombre, **clases):
    m = types.ModuleType(nombre)
    for k, v in clases.items(): setattr(m, k, v)
    m.__getattr__ = lambda n: Dummy if not n.startswith('__') else (_ for _ in ()).throw(AttributeError(n))
    sys.modules[nombre] = m
    return m

def instalar(fuentes=('render.py', 'vista.py', 'vista_diseno.py')):
    """Registra PySide6 y OpenGL simulados; hay que llamarla antes de importar ventana.py o ventana_diseno.py."""
    _modulo('PySide6'); _modulo('PySide6.QtOpenGLWidgets')
    _modulo('PySide6.QtCore', Signal=lambda *a, **k: _Senal(), QUrl=Url)
    _modulo('PySide6.QtWidgets', QLabel=Etiqueta, QPushButton=Boton, QMessageBox=Aviso, QSpinBox=Numero, QDoubleSpinBox=Numero, QCheckBox=Casilla,
            QFileDialog=Dialogo, QToolTip=Tooltip, QApplication=Aplicacion)
    _modulo('PySide6.QtGui', QAction=Accion, QShortcut=Atajo, QKeySequence=Secuencia, QDesktopServices=Escritorio)
    fuente = ''.join(open(f, encoding='utf-8').read() for f in fuentes)
    nombres = set(re.findall(r'\b(gl[A-Z]\w*|GL_\w+)\b', fuente))
    gl = types.ModuleType('OpenGL.GL')
    for n in nombres: setattr(gl, n, (lambda *a, **k: None) if n.startswith('gl') else 1)
    gl.__all__ = sorted(nombres)
    sys.modules['OpenGL'] = types.ModuleType('OpenGL'); sys.modules['OpenGL.GL'] = gl
