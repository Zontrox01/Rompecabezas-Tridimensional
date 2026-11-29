"""Ventana principal (PySide6). Toda la logica esta en partida.py."""
import json, os
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QListWidget,
                               QListWidgetItem, QPushButton, QMessageBox, QFileDialog, QSizePolicy, QToolTip)
from PySide6.QtGui import QColor, QBrush, QShortcut, QKeySequence, QAction, QActionGroup, QDesktopServices
from PySide6.QtCore import Qt, QUrl
from partida import Partida, ORDEN, NOMBRE_NIVEL
from vista import VistaPieza, VistaTablero
import ayudas
import acerca

RUTA_SESION = os.path.join(os.path.expanduser('~'), '.rompecabezas_cubos', 'sesion.json')
RUTA_AYUDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ayuda.html')       # guia del jugador
COLOR_TIPO = {'centro': '#b8b8c2', 'cara': '#4d8ce6', 'arista': '#4dc773', 'esquina': '#f29a40'}

class Ventana(QMainWindow):
    def __init__(self):
        super().__init__()
        self.p = Partida()
        self.mostrando = False                 # modo "mostrar solucion"
        self.alambre = False                   # piezas en wireframe
        self.celdas = False                    # mostrar tambien las celdas colindantes donde la pieza no encaja
        self.vertices = False                  # mostrar las flechas circulares de giro desde los vertices (en el tablero)
        self._diseno = None                    # ventana del disenador de piezas para impresion 3D (se crea al abrirla)
        self.ayudas = True                     # etiquetas de ayuda al detener el raton 3 s
        self._construir()
        self._construir_menu()
        self._cargar_auto()
        self.refrescar()

    # ---------- interfaz
    def _construir(self):
        centro = QWidget(); self.setCentralWidget(centro)
        raiz = QHBoxLayout(centro)
        # izquierda: solo la bandeja
        izq = QVBoxLayout(); raiz.addLayout(izq, 0)
        izq.addWidget(QLabel('<b>Bandeja de piezas</b>'))
        self.lista = QListWidget(); self.lista.setFixedWidth(230)
        self.lista.currentItemChanged.connect(self._al_elegir_pieza)
        izq.addWidget(self.lista, 1)
        # centro: inspector de pieza; la pieza se gira con las zonas calientes (sin dibujar) de sus caras y de sus vertices
        cen = QVBoxLayout(); raiz.addLayout(cen, 1)
        self.tit_pieza = QLabel(); cen.addWidget(self.tit_pieza)
        self.vp = VistaPieza(); cen.addWidget(self.vp, 1)
        self.vp.reposo.connect(lambda pos: self._ayuda_contextual(self.vp, pos))
        self.vp.clic.connect(self._al_clic_pieza)
        self.btn_pasar = QPushButton('Pasar pieza al tablero  ▶'); self.btn_pasar.clicked.connect(self._pasar)
        self.btn_pasar.setStyleSheet('QPushButton { font-weight: bold; padding: 6px; }')
        cen.addWidget(self.btn_pasar)
        # atajos de teclado: Esc deselecciona, Intro encaja, A/D, Q/E y W/S mueven la pieza por el tablero
        QShortcut(QKeySequence(Qt.Key_Escape), self).activated.connect(self._deseleccionar)
        for tecla, d in (('D', (1, 0, 0)), ('A', (-1, 0, 0)), ('E', (0, 1, 0)), ('Q', (0, -1, 0)), ('S', (0, 0, 1)), ('W', (0, 0, -1))):
            QShortcut(QKeySequence(tecla), self).activated.connect(lambda dd=d: self._mover(*dd))
        for t in (Qt.Key_Return, Qt.Key_Enter):
            QShortcut(QKeySequence(t), self).activated.connect(self._encajar)
        # derecha: tablero y linea de estado
        der = QVBoxLayout(); raiz.addLayout(der, 2)
        der.addWidget(QLabel('<b>Tablero</b>'))
        self.vt = VistaTablero(self.p.tablero); self.vt.clic.connect(self._al_clic_tablero)
        self.vt.reposo.connect(lambda pos: self._ayuda_contextual(self.vt, pos))
        self.vt.girar.connect(self._girar_bloque)
        der.addWidget(self.vt, 1)
        self.estado = self._etiqueta(''); der.addWidget(self.estado)
    def _etiqueta(self, texto):
        """Texto con ajuste de linea que nunca obliga a ensanchar la ventana."""
        et = QLabel(texto); et.setTextFormat(Qt.RichText); et.setWordWrap(True)
        et.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)
        return et
    def _accion(self, menu, texto, atajo, fn):
        a = QAction(texto, self); a.setShortcut(QKeySequence(atajo))
        a.triggered.connect(lambda _=False: fn()); menu.addAction(a)
        return a
    def _construir_menu(self):
        mb = self.menuBar()
        m = mb.addMenu('&Archivo')
        self.a_cargar = self._accion(m, 'Cargar sesión…', 'Ctrl+O', self._cargar_de)
        self.a_guardar = self._accion(m, 'Guardar sesión…', 'Ctrl+S', self._guardar_como)
        m.addSeparator()
        self.a_diseno = self._accion(m, 'Diseño impresión 3D', 'Ctrl+D', self._abrir_diseno)
        m.addSeparator()
        self.a_salir = self._accion(m, 'Salir', 'Ctrl+Q', self.close)
        m = mb.addMenu('&Preferencias')
        sub = m.addMenu('Nivel de dificultad')
        grupo = QActionGroup(self); grupo.setExclusive(True); self.a_niveles = {}
        for i, n in enumerate(ORDEN):
            a = QAction(self.p.etiqueta_nivel(n), self); a.setCheckable(True); a.setShortcut(QKeySequence('Ctrl+%d' % (i + 1)))
            a.triggered.connect(lambda _=False, nn=n: self._cambiar_nivel(nn))
            grupo.addAction(a); sub.addAction(a); self.a_niveles[n] = a
        self.a_reiniciar = self._accion(m, 'Reiniciar nivel', 'Ctrl+R', self._reiniciar)
        m.addSeparator()
        self.a_alambre = self._accion(m, 'Mostrar Wireframe', 'F2', self._alternar_alambre)
        self.a_sobrantes = self._accion(m, 'Ocultar piezas sobrantes', 'F3', self._alternar_sobrantes)
        self.a_celdas = self._accion(m, 'Mostrar celdas colindantes', 'F4', self._alternar_celdas)
        self.a_vertices = self._accion(m, 'Mostrar rotación desde vértices', 'F6', self._alternar_vertices)
        self.a_ayudas = self._accion(m, 'Ocultar ayudas', 'F1', self._alternar_ayudas)
        self.a_solucion = self._accion(m, 'Mostrar solución', 'F5', self._alternar_solucion)
        m = mb.addMenu('A&yuda')
        self.a_ayuda = self._accion(m, 'Ayuda', 'Shift+F1', self._abrir_ayuda)
        self.a_acerca = self._accion(m, 'Acerca de…', 'Ctrl+F1', self._acerca)
    def _actualizar_menu(self):
        self.a_niveles[self.p.nivel].setChecked(True)
        self.a_alambre.setText('Mostrar Sólido' if self.alambre else 'Mostrar Wireframe')
        self.a_sobrantes.setText('Mostrar piezas sobrantes' if self.p.ocultar_sobrantes else 'Ocultar piezas sobrantes')
        self.a_celdas.setText('Ocultar celdas colindantes' if self.celdas else 'Mostrar celdas colindantes')
        self.a_vertices.setText('Ocultar rotación desde vértices' if self.vertices else 'Mostrar rotación desde vértices')
        self.a_ayudas.setText('Ocultar ayudas' if self.ayudas else 'Mostrar ayudas')
        self.btn_pasar.setToolTip(ayudas.PASAR if self.ayudas else '')
        self.lista.setToolTip(ayudas.BANDEJA if self.ayudas else '')
        self.a_solucion.setText('Ocultar solución' if self.mostrando else 'Mostrar solución')
    def _ayuda_contextual(self, vista, pos):
        """Etiqueta de ayuda tras 3 s con el raton quieto (solo si las ayudas estan activas). El texto depende de la zona que hay
        bajo el cursor: los iconos de giro del bloque, una flecha, una celda verde, la pieza flotante, una pieza colocada..."""
        if not self.ayudas:
            return
        punto = vista.mapFromGlobal(pos); x, y = punto.x(), punto.y()
        if vista is self.vt:
            if self.mostrando:
                texto = ayudas.SOLUCION
            else:
                obj = self.vt.objeto_ayuda(x, y)
                puede = self.p.puede_mover(*obj[1]) if obj and obj[0] == 'mover' else None
                texto = ayudas.texto_tablero(obj, self.p.sel, self.p.flotante, puede)
        else:
            texto = ayudas.texto_pieza(self.vp.objeto_en(x, y) if self.p.sel else None, self.p.sel)
        if texto:
            QToolTip.showText(pos, texto, vista, vista.rect(), 30000)

    # ---------- refresco
    def refrescar(self):
        self.vt.tablero = self.p.tablero
        self.setWindowTitle('Rompecabezas Tridimensional — %s' % self.p.etiqueta_nivel())
        self._rellenar_bandeja()
        self._actualizar_vistas()
    def _rellenar_bandeja(self):
        self.lista.blockSignals(True); self.lista.clear()
        puestas = self.p.colocadas(); fila = -1
        for pid in self.p.visibles():
            pz = self.p.piezas[pid]
            it = QListWidgetItem('%s%s' % (pz.nombre, '   ✓ en el tablero' if pid in puestas else ''))
            it.setData(Qt.UserRole, pid)
            col = QColor(COLOR_TIPO[pz.tipo])
            if pid in puestas:
                col = QColor('#555a66'); it.setFlags(it.flags() & ~Qt.ItemIsSelectable & ~Qt.ItemIsEnabled)
            it.setForeground(QBrush(col)); self.lista.addItem(it)
            if pid == self.p.sel:
                fila = self.lista.count() - 1
        if fila >= 0:
            self.lista.setCurrentRow(fila)
        self.lista.blockSignals(False)
    def _actualizar_vistas(self):
        self.vp.alambre = self.vt.alambre = self.alambre
        self.vt.mostrar_vertices = self.vertices
        self.vp.pieza = self.p.piezas[self.p.sel] if self.p.sel else None
        self.vp.ori = self.p.ori
        if self.mostrando:
            dims, lista = self.p.solucion_nivel()
            self.vt.solucion = {'dims': dims, 'piezas': lista}
        else:
            self.vt.solucion = None
        self.lista.setEnabled(not self.mostrando)
        self.vt.fantasmas = [] if self.mostrando else self.p.fantasmas(self.celdas)
        est = self.p.estado_flotante()
        self.vt.flotante = ({'celda': self.p.flotante, 'pieza': self.p.piezas[self.p.sel], 'ori': self.p.ori, 'estado': est[0]}
                            if est else None)
        self.btn_pasar.setEnabled(self.p.sel is not None and not self.mostrando)
        if self.p.sel:
            pz = self.p.piezas[self.p.sel]
            self.tit_pieza.setText('<b>Pieza seleccionada:</b> %s' % pz.nombre)
        else:
            self.tit_pieza.setText('<b>Pieza seleccionada:</b> ninguna (elige una en la bandeja)')
        nivel = NOMBRE_NIVEL[self.p.nivel]
        txt = 'Nivel %s: %d de %d cubos colocados · movimientos: %d' % (nivel, len(self.p.tablero.celdas), self.p.n_cubos(), self.p.movimientos[self.p.nivel])
        if self.p.nivel in self.p.completados:
            txt += ' · <b>¡figura completada!</b>'
        if est:
            txt += ' · ' + {'lejos': 'Pieza en el tablero, separada del bloque. ' + est[1],
                            'encaja': '<b>La pieza encaja aquí.</b> Pulsa Intro para encajarla.',
                            'noencaja': 'Aquí no encaja: ' + est[1]}[est[0]]
        elif self.p.sel:
            txt += ' · Pulsa «Pasar pieza al tablero» para colocarla.'
        if self.mostrando:
            txt = ('Solución del nivel %s: cada cubo está en su posición y orientación correctas, separado una celda de los demás, '
                   'con su número en el centro de cada cara. Vuelve a elegir «Mostrar/Ocultar solución» (F5) para volver a tu tablero.' % nivel)
        self.estado.setText(txt)
        self._actualizar_menu()
        self.vp.update(); self.vt.update()

    # ---------- eventos de la bandeja y del tablero
    def _al_elegir_pieza(self, actual, _previo):
        self.p.seleccionar(actual.data(Qt.UserRole) if actual else None)
        self._actualizar_vistas()
    def _al_clic_pieza(self, x, y, boton):
        """Clic en las zonas calientes (sin dibujar) de la pieza seleccionada: giro sobre un eje o desde un vertice."""
        if boton != 1 or not self.p.sel or self.mostrando:
            return
        obj = self.vp.objeto_en(x, y)
        if obj and obj[0] == 'flecha':
            self.p.rotar(obj[1], obj[2]); self._actualizar_vistas()
        elif obj and obj[0] == 'vertice':
            self.p.rotar_vertice(obj[1]); self._actualizar_vistas()
    def _al_clic_tablero(self, x, y, boton):
        if self.mostrando:
            return
        if boton == 2:                                   # clic derecho: quitar pieza, o deseleccionar si no hay ninguna
            obj = self.vt.objeto_en(x, y, solo_piezas=True)
            if obj and obj[0] == 'pieza' and self.p.quitar(obj[1]):
                self.refrescar(); self._autoguardar()
            else:
                self._deseleccionar()
            return
        obj = self.vt.objeto_en(x, y)
        if not obj:
            return
        if obj[0] == 'flecha':                           # flecha de giro de la pieza flotante
            self.p.rotar(obj[1], obj[2]); self._actualizar_vistas()
        elif obj[0] == 'vertice':                        # flecha circular de un vertice: giro sobre ese vertice
            self.p.rotar_vertice(obj[1]); self._actualizar_vistas()
        elif obj[0] == 'mover':                          # flecha de desplazamiento junto a una cara
            self._mover(*obj[1])
        elif obj[0] == 'fantasma':                       # la pieza solo se coloca con un clic en una celda verde o con Intro
            self._tras_colocar(*self.p.colocar(obj[1]))
    def _tras_colocar(self, ok, motivo, nuevo):
        if not ok:
            self.estado.setText('No encaja: ' + motivo); return
        self.refrescar(); self._autoguardar()
        if nuevo:
            QMessageBox.information(self, '¡Enhorabuena!', '¡Has formado la figura %s en %d movimientos!' % (NOMBRE_NIVEL[self.p.nivel], self.p.movimientos[self.p.nivel]))
    def _pasar(self):
        if self.p.pasar_al_tablero():
            self._actualizar_vistas()
    def _mover(self, dx, dy, dz):
        if self.p.flotante is None:
            return
        if self.p.mover_flotante(dx, dy, dz):
            self._actualizar_vistas()
        else:
            self.estado.setText('No se puede mover más en esa dirección (borde del tablero o celda ocupada).')
    def _girar_bloque(self, eje):
        """Gira 90 grados todo el bloque de piezas colocadas alrededor del eje X, Y o Z."""
        if self.mostrando or not self.p.tablero.celdas:
            return
        self.p.girar_bloque(eje); self.refrescar(); self._autoguardar()
    def _encajar(self):
        if self.p.flotante is not None:
            self._tras_colocar(*self.p.encajar())
    def _deseleccionar(self):
        self.p.deseleccionar()
        self.lista.blockSignals(True); self.lista.setCurrentRow(-1); self.lista.clearSelection(); self.lista.blockSignals(False)
        self._actualizar_vistas()

    # ---------- acciones del menu
    def _cambiar_nivel(self, nivel):
        self.p.cambiar_nivel(nivel); self.refrescar()
    def _reiniciar(self):
        if QMessageBox.question(self, 'Reiniciar nivel', '¿Quitar todas las piezas del tablero de este nivel?') == QMessageBox.Yes:
            self.p.reiniciar(); self.refrescar(); self._autoguardar()
    def _alternar_alambre(self):
        self.alambre = not self.alambre; self._actualizar_vistas(); self._autoguardar()
    def _alternar_sobrantes(self):
        self.p.poner_ocultar_sobrantes(not self.p.ocultar_sobrantes); self.refrescar(); self._autoguardar()
    def _alternar_celdas(self):
        self.celdas = not self.celdas; self._actualizar_vistas(); self._autoguardar()
    def _alternar_vertices(self):
        self.vertices = not self.vertices; self._actualizar_vistas(); self._autoguardar()
    def _alternar_ayudas(self):
        self.ayudas = not self.ayudas
        if not self.ayudas:
            QToolTip.hideText()
        self._actualizar_menu(); self._autoguardar()
    def _alternar_solucion(self):
        self.mostrando = not self.mostrando
        if self.mostrando:
            self.p.deseleccionar()
        self.refrescar()

    # ---------- diseño de las piezas para impresion 3D
    def _abrir_diseno(self):
        """Abre el diseñador de piezas para impresion 3D. El juego se oculta mientras tanto y reaparece al volver."""
        import ventana_diseno
        if self._diseno is None:
            self._diseno = ventana_diseno.VentanaDiseno(self)
        self._autoguardar()
        self._diseno.resize(self.size())
        self._diseno.show(); self.hide()

    # ---------- menu Ayuda
    def _abrir_ayuda(self):
        """Abre la guia del jugador (una pagina web que se ve en el navegador)."""
        if not os.path.exists(RUTA_AYUDA):
            QMessageBox.warning(self, 'Ayuda', 'No se encuentra la guía del jugador (ayuda.html).'); return
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(RUTA_AYUDA)):
            QMessageBox.warning(self, 'Ayuda', 'No se pudo abrir la guía en el navegador.\nÁbrela a mano desde:\n%s' % RUTA_AYUDA)
    def _acerca(self):
        QMessageBox.about(self, 'Acerca de ' + acerca.NOMBRE, acerca.html())

    # ---------- sesion
    def _datos_sesion(self):
        d = self.p.a_dict()
        d['vista'] = {'alambre': self.alambre, 'celdas': self.celdas, 'ayudas': self.ayudas, 'vertices': self.vertices}
        return d
    def _aplicar_sesion(self, d):
        """Carga una sesion. Devuelve False si se guardo con otro juego de piezas."""
        if self.p.de_dict(d) is False:
            return False
        v = d.get('vista', {})
        self.alambre = bool(v.get('alambre', self.alambre)); self.celdas = bool(v.get('celdas', self.celdas))
        self.ayudas = bool(v.get('ayudas', self.ayudas)); self.vertices = bool(v.get('vertices', self.vertices))
        return True
    def _guardar(self, ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(self._datos_sesion(), f, ensure_ascii=False, indent=1)
    def _autoguardar(self):
        try: self._guardar(RUTA_SESION)
        except OSError: pass
    def _cargar_auto(self):
        if os.path.exists(RUTA_SESION):
            try:
                with open(RUTA_SESION, encoding='utf-8') as f: self._aplicar_sesion(json.load(f))
            except (OSError, ValueError): pass
    def _guardar_como(self):
        ruta, _ = QFileDialog.getSaveFileName(self, 'Guardar sesión', RUTA_SESION, 'Sesión (*.json)')
        if ruta: self._guardar(ruta)
    def _cargar_de(self):
        ruta, _ = QFileDialog.getOpenFileName(self, 'Cargar sesión', os.path.dirname(RUTA_SESION), 'Sesión (*.json)')
        if ruta:
            try:
                with open(ruta, encoding='utf-8') as f: cargada = self._aplicar_sesion(json.load(f))
            except (OSError, ValueError) as e:
                QMessageBox.warning(self, 'Sesión', 'No se pudo cargar: %s' % e); return
            if not cargada:
                QMessageBox.warning(self, 'Sesión', 'Esa sesión se guardó con otro juego de piezas y no se puede cargar.'); return
            self.refrescar()
    def closeEvent(self, e):
        self._autoguardar(); super().closeEvent(e)
