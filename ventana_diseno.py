"""Ventana del disenador de piezas para impresion 3D (PySide6). Toda la logica esta en diseno.py."""
import os
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QGroupBox, QFormLayout, QDoubleSpinBox, QSpinBox,
                               QCheckBox, QPushButton, QMessageBox, QFileDialog, QToolTip, QSizePolicy, QApplication)
from PySide6.QtGui import QAction, QKeySequence, QDesktopServices
from PySide6.QtCore import Qt, QUrl
import diseno as D
import ayudas
import acerca
from vista_diseno import VistaDiseno3D, VistaPlanos
from flechas import nueva_orientacion

RUTA_AYUDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ayuda_diseno.html')       # guia del diseñador
GRUPOS = [('Cubo', ['lado', 'desplazamiento']), ('Tetones', ['radio_teton', 'largo_teton']),
          ('Agujeros', ['holgura', 'prof_extra']), ('Calidad de la malla', ['segmentos'])]

class VentanaDiseno(QMainWindow):
    def __init__(self, juego=None):
        super().__init__()
        self.juego = juego                                   # ventana del juego a la que se vuelve
        self.d = D.Diseno(juego.p.piezas if juego is not None else None)
        self.setWindowTitle('Diseño de piezas para impresión 3D')
        self.ultima_carpeta = os.path.expanduser('~')
        self.ultima_config = os.path.join(os.path.expanduser('~'), 'diseno_piezas.json')
        self._construir()
        self._construir_menu()
        self._cargar_auto()
        self.refrescar()

    # ---------- interfaz
    def _etiqueta(self, texto=''):
        et = QLabel(texto); et.setTextFormat(Qt.RichText); et.setWordWrap(True)
        et.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)
        return et
    def _construir(self):
        centro = QWidget(); self.setCentralWidget(centro)
        raiz = QHBoxLayout(centro)
        # izquierda: opciones de diseño (como la bandeja del juego)
        izq = QVBoxLayout()
        izq.addWidget(QLabel('<b>Opciones de diseño</b>'))
        self.info_pieza = self._etiqueta('Pieza: <b>21.Cara.01</b>, la que mejor representa las distancias más delicadas. '
                                         'Las medidas valen para las 27 piezas.')
        self.info_pieza.setToolTip(ayudas.OPCIONES)
        izq.addWidget(self.info_pieza)
        self.spins = {}
        defs = {p[0]: p for p in D.PARAMETROS}
        for titulo, claves in GRUPOS:
            caja = QGroupBox(titulo); form = QFormLayout(caja)
            for c in claves:
                clave, etiqueta, unidad, mn, mx, paso, dec, ayuda = defs[c]
                sp = QSpinBox() if c == 'segmentos' else QDoubleSpinBox()
                sp.setRange(mn, mx); sp.setSingleStep(paso)
                if c != 'segmentos':
                    sp.setDecimals(dec)
                if unidad:
                    sp.setSuffix(' ' + unidad)
                sp.setKeyboardTracking(False)                 # el valor se aplica al terminar de escribir
                sp.setToolTip(ayuda)
                sp.valueChanged.connect(lambda valor, k=c: self._cambia(k, valor))
                form.addRow(etiqueta + ':', sp); self.spins[c] = sp
                if c == 'desplazamiento':
                    self.chk_auto = QCheckBox('Automática (un cuarto del lado)')
                    self.chk_auto.toggled.connect(self._auto); form.addRow('', self.chk_auto)
            izq.addWidget(caja)
        self.lbl_derivados = self._etiqueta(); izq.addWidget(self.lbl_derivados)
        self.lbl_avisos = self._etiqueta(); izq.addWidget(self.lbl_avisos)
        self.btn_defecto = QPushButton('Valores por defecto'); self.btn_defecto.clicked.connect(self._defecto)
        izq.addWidget(self.btn_defecto)
        izq.addStretch(1)
        panel = QWidget(); panel.setLayout(izq); panel.setFixedWidth(330); raiz.addWidget(panel, 0)
        # centro: vista 3D de la pieza (mismo codigo que «Pieza seleccionada» del juego)
        cen = QVBoxLayout(); raiz.addLayout(cen, 1)
        cen.addWidget(QLabel('<b>Vista 3D de la pieza</b>'))
        self.vista = VistaDiseno3D(self.d)
        self.vista.reposo.connect(self._ayuda_3d)
        self.vista.clic.connect(self._al_clic_vista)
        cen.addWidget(self.vista, 1)
        # derecha: las seis caras en planta y el detalle del encaje, siempre en alambre
        der = QVBoxLayout(); raiz.addLayout(der, 1)
        der.addWidget(QLabel('<b>Vista de las piezas y detalle</b>'))
        der.addWidget(QLabel('Las seis caras en planta'))
        self.planta = VistaPlanos(); self.planta.setToolTip(ayudas.PLANTA); der.addWidget(self.planta, 5)
        der.addWidget(QLabel('Detalle del encaje de un tetón con un agujero'))
        self.detalle = VistaPlanos(); self.detalle.setToolTip(ayudas.DETALLE); der.addWidget(self.detalle, 4)

    def _accion(self, menu, texto, atajo, fn):
        a = QAction(texto, self); a.setShortcut(QKeySequence(atajo))
        a.triggered.connect(lambda _=False: fn()); menu.addAction(a)
        return a
    def _construir_menu(self):
        mb = self.menuBar()
        m = mb.addMenu('&Archivo')
        self.a_guardar = self._accion(m, 'Guardar configuración…', 'Ctrl+S', self._guardar_config)
        self.a_cargar = self._accion(m, 'Cargar configuración…', 'Ctrl+O', self._cargar_config)
        self.a_generar = self._accion(m, 'Generar archivos STL…', 'Ctrl+G', self._generar)
        m.addSeparator()
        self.a_volver = self._accion(m, 'Volver al juego', 'Ctrl+W', self._volver)
        m = mb.addMenu('&Preferencias')
        self.a_alambre = self._accion(m, 'Mostrar Wireframe', 'F2', self._alternar_alambre)
        m = mb.addMenu('A&yuda')
        self.a_ayuda = self._accion(m, 'Ayuda', 'Shift+F1', self._abrir_ayuda)
        self.a_acerca = self._accion(m, 'Acerca de…', 'Ctrl+F1', self._acerca)

    # ---------- refresco
    def refrescar(self):
        v = self.d.valores
        for c, sp in self.spins.items():
            sp.blockSignals(True); sp.setValue(int(v[c]) if c == 'segmentos' else v[c]); sp.blockSignals(False)
        self.chk_auto.blockSignals(True); self.chk_auto.setChecked(v['desplazamiento_auto']); self.chk_auto.blockSignals(False)
        self.spins['desplazamiento'].setEnabled(not v['desplazamiento_auto'])
        self.vista.alambre = self.d.alambre; self.vista.ori = self.d.ori
        self.planta.poner(self.d.planta()); self.detalle.poner(self.d.detalle())
        der = self.d.derivados()
        txt = ('Ø tetón <b>%.2f</b> mm · Ø agujero <b>%.2f</b> mm<br>Profundidad del agujero <b>%.2f</b> mm'
               % (der['diametro_teton'], der['diametro_agujero'], der['profundidad_agujero']))
        if 'pared_agujeros' in der:
            txt += '<br>Pared entre agujeros de caras contiguas <b>%.2f</b> mm<br>Volumen de la pieza ≈ <b>%d</b> mm³' % (der['pared_agujeros'], round(der['volumen']))
        self.lbl_derivados.setText(txt)
        errores, avisos = self.d.errores(), self.d.avisos()
        if errores:
            self.lbl_avisos.setText(''.join('<p style="color:#e85a5a">✖ %s</p>' % e for e in errores))
        elif avisos:
            self.lbl_avisos.setText(''.join('<p style="color:#e0a020">⚠ %s</p>' % a for a in avisos))
        else:
            self.lbl_avisos.setText('<p style="color:#3fae66">✔ Las medidas son válidas.</p>')
        self.a_alambre.setText('Mostrar Sólido' if self.d.alambre else 'Mostrar Wireframe')
        self.vista.update()

    # ---------- eventos
    def _cambia(self, clave, valor):
        self.d.poner(clave, valor); self.refrescar(); self._autoguardar()
    def _auto(self, estado):
        self.d.poner('desplazamiento_auto', estado); self.refrescar(); self._autoguardar()
    def _defecto(self):
        self.d.defecto(); self.refrescar(); self._autoguardar()
    def _alternar_alambre(self):
        self.d.alambre = not self.d.alambre; self.refrescar(); self._autoguardar()
    def _al_clic_vista(self, x, y, boton):
        """Zonas calientes (sin dibujar) de la pieza: giro sobre un eje o desde un vertice, como en el juego."""
        if boton != 1:
            return
        obj = self.vista.objeto_en(x, y)
        if obj:
            self.d.ori = nueva_orientacion(self.d.ori, obj); self.refrescar()
    def _ayuda_3d(self, pos):
        punto = self.vista.mapFromGlobal(pos)
        QToolTip.showText(pos, ayudas.texto_diseno_3d(self.vista.objeto_en(punto.x(), punto.y())), self.vista, self.vista.rect(), 30000)

    # ---------- archivo
    def _guardar_config(self):
        ruta, _ = QFileDialog.getSaveFileName(self, 'Guardar configuración', self.ultima_config, 'Configuración de diseño (*.json)')
        if ruta:
            try:
                self.d.guardar(ruta)
            except OSError as e:
                QMessageBox.warning(self, 'Guardar configuración', 'No se pudo guardar: %s' % e); return
            self.ultima_config = ruta
            self.statusBar().showMessage('Configuración guardada en %s' % ruta, 8000)
    def _cargar_config(self):
        ruta, _ = QFileDialog.getOpenFileName(self, 'Cargar configuración', os.path.dirname(self.ultima_config), 'Configuración de diseño (*.json)')
        if ruta:
            try:
                self.d.cargar(ruta)
            except (OSError, ValueError) as e:
                QMessageBox.warning(self, 'Cargar configuración', 'No se pudo cargar: %s' % e); return
            self.ultima_config = ruta; self.refrescar(); self._autoguardar()
            self.statusBar().showMessage('Configuración cargada de %s' % ruta, 8000)
    def _generar(self):
        errores = self.d.errores()
        if errores:
            QMessageBox.warning(self, 'Generar archivos STL', 'Con estas medidas no se pueden generar las piezas:\n\n- ' + '\n- '.join(errores)); return
        avisos = self.d.avisos()
        if avisos and QMessageBox.question(self, 'Generar archivos STL', 'Hay avisos sobre las medidas:\n\n- ' + '\n- '.join(avisos) + '\n\n¿Generar los archivos de todos modos?') != QMessageBox.Yes:
            return
        carpeta = QFileDialog.getExistingDirectory(self, 'Elige la carpeta de destino de los archivos STL', self.ultima_carpeta)
        if not carpeta:
            return
        self.ultima_carpeta = carpeta
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            rutas = self.d.generar(carpeta)
        except (OSError, ValueError) as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, 'Generar archivos STL', 'No se pudieron generar los archivos: %s' % e); return
        QApplication.restoreOverrideCursor()
        self.statusBar().showMessage('Generados %d archivos en %s' % (len(rutas), carpeta), 10000)
        if QMessageBox.question(self, 'Archivos generados', 'Se han generado %d archivos STL (las 27 piezas y 2 bloques de prueba de ajuste) en:\n%s\n\n¿Abrir la carpeta?' % (len(rutas), carpeta)) == QMessageBox.Yes:
            QDesktopServices.openUrl(QUrl.fromLocalFile(carpeta))
    def _volver(self):
        self.close()
    def closeEvent(self, e):
        self._autoguardar()
        if self.juego is not None:                       # al cerrar el diseñador se vuelve al juego
            self.juego.show(); self.juego.activateWindow()
        super().closeEvent(e)

    # ---------- ayuda
    def _abrir_ayuda(self):
        if not os.path.exists(RUTA_AYUDA):
            QMessageBox.warning(self, 'Ayuda', 'No se encuentra la guía del diseñador (ayuda_diseno.html).'); return
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(RUTA_AYUDA)):
            QMessageBox.warning(self, 'Ayuda', 'No se pudo abrir la guía en el navegador.\nÁbrela a mano desde:\n%s' % RUTA_AYUDA)
    def _acerca(self):
        QMessageBox.about(self, 'Acerca de ' + acerca.NOMBRE, acerca.html())

    # ---------- configuracion automatica
    def _autoguardar(self):
        try: self.d.guardar(D.RUTA_CONFIG)
        except OSError: pass
    def _cargar_auto(self):
        if os.path.exists(D.RUTA_CONFIG):
            try: self.d.cargar(D.RUTA_CONFIG)
            except (OSError, ValueError): pass
