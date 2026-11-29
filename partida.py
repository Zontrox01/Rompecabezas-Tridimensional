"""Estado y reglas de la partida (sin interfaz grafica, por eso se puede probar sin pantalla)."""
import itertools
from modelo import *

ORDEN = ['2x2x2', '3x2x2', '3x3x2', '3x3x3']          # de menor a mayor dificultad (numero de cubos)
NOMBRE_NIVEL = {'2x2x2': '2x2x2', '3x2x2': '2x2x3', '3x3x2': '2x3x3', '3x3x3': '3x3x3'}   # como se muestran al usuario
ORI0 = ROT_INDICE[((1, 0, 0), (0, 1, 0), (0, 0, 1))]
NOMBRE_DIR = {(0, 1, 0): 'arriba', (0, -1, 0): 'abajo', (-1, 0, 0): 'izquierda',
              (1, 0, 0): 'derecha', (0, 0, 1): 'delante', (0, 0, -1): 'detrás'}

class Partida:
    def __init__(self, piezas=None, datos=None):
        if piezas is None:
            piezas, datos = cargar()
        self.piezas, self.datos = piezas, datos
        self.niveles = datos['niveles']
        self.tableros = {n: Tablero(piezas, 7) for n in ORDEN}
        self.movimientos = {n: 0 for n in ORDEN}
        self.completados = set()
        self.nivel = ORDEN[0]
        self.sel = None
        self.ori = ORI0
        self.ocultar_sobrantes = False  # oculta de la bandeja las piezas que no se usan en el nivel
        self.flotante = None            # celda de la pieza seleccionada cuando se ha pasado al tablero sin colocar
    # --- consultas
    @property
    def tablero(self):
        return self.tableros[self.nivel]
    def dims(self):
        return tuple(self.niveles[self.nivel]['dims'])
    def etiqueta_nivel(self, nivel=None):
        """Nombre del nivel para el usuario, p. ej. '2x2x3 (12 piezas)'."""
        n = nivel or self.nivel
        return '%s (%d piezas)' % (NOMBRE_NIVEL[n], self.n_cubos(n))
    def n_cubos(self, nivel=None):
        d = self.niveles[nivel or self.nivel]['dims']
        return d[0] * d[1] * d[2]
    def colocadas(self):
        return {pid for pid, _ in self.tablero.celdas.values()}
    def visibles(self):
        ids = sorted(self.piezas, key=lambda x: (ORDEN_TIPOS.index(self.piezas[x].tipo), x))
        if self.ocultar_sobrantes:
            ids = [p for p in ids if p in set(self.niveles[self.nivel]['piezas'])]
        return ids
    def solucion_nivel(self):
        """Solucion del nivel actual para mostrarla: (dims, [(id_pieza, celda, orientacion)])."""
        niv = self.niveles[self.nivel]
        return tuple(niv['dims']), [(pid, tuple(c), ri) for pid, c, ri in niv['solucion']]
    def fantasmas(self, rojas=True):
        """Celdas candidatas para la pieza seleccionada: [(celda, encaja)]. Con rojas=False solo las que encajan."""
        if self.sel is None:
            return []
        res = [(c, self.tablero.evaluar(self.sel, self.ori, c)[0]) for c in self.tablero.candidatas()]
        return res if rojas else [x for x in res if x[1]]
    def motivo(self, celda):
        return self.tablero.evaluar(self.sel, self.ori, celda)[1]
    def info_caras(self):
        """[(c1, 'Arriba', simbolo, hacia donde mira ahora)] de la pieza seleccionada."""
        if self.sel is None:
            return []
        p = self.piezas[self.sel]; R = ROTS[self.ori]
        return [(c, NOMBRE_CARA[c], p.caras[c], NOMBRE_DIR[aplicar(R, RED[c][0])]) for c in CARAS]
    # --- acciones
    def seleccionar(self, pid):
        if pid is None or pid not in self.visibles() or pid in self.colocadas():
            self.sel = None
            return False
        if pid != self.sel:
            self.sel = pid; self.ori = ORI0; self.flotante = None
        return True
    def deseleccionar(self):
        self.sel = None; self.flotante = None
    def _celda_inicial(self):
        """Celda libre separada del bloque montado (sin ninguna pieza en las 26 celdas de alrededor), la mas cercana a el."""
        tab = self.tablero; n = tab.n
        if not tab.celdas:
            return (n // 2, n // 2, n // 2)
        ocup = list(tab.celdas)
        cen = [sum(c[i] for c in ocup) / len(ocup) for i in range(3)]
        mejor = None
        for x, y, z in itertools.product(range(n), repeat=3):
            if any(max(abs(x - o[0]), abs(y - o[1]), abs(z - o[2])) <= 1 for o in ocup):
                continue
            d = (x - cen[0]) ** 2 + (y - cen[1]) ** 2 + (z - cen[2]) ** 2
            clave = (round(d, 6), -(x + z), y)
            if mejor is None or clave < mejor[0]:
                mejor = (clave, (x, y, z))
        return mejor[1] if mejor else (n // 2, n // 2, n // 2)
    def pasar_al_tablero(self):
        """Pasa la pieza seleccionada al tablero, sin colocar y separada del bloque. Mantiene su orientacion."""
        if self.sel is None:
            return False
        self.flotante = self._celda_inicial()
        return True
    def mover_flotante(self, dx, dy, dz):
        if self.flotante is None:
            return False
        c = (self.flotante[0] + dx, self.flotante[1] + dy, self.flotante[2] + dz)
        if not self.tablero.dentro(c) or c in self.tablero.celdas:
            return False
        self.flotante = c
        return True
    def estado_flotante(self):
        """None, o (estado, motivo): 'lejos' (no toca el bloque), 'encaja' o 'noencaja' en la celda actual."""
        if self.flotante is None or self.sel is None:
            return None
        tab = self.tablero
        if tab.celdas and not any(vecino(self.flotante, d) in tab.celdas for d in DIRS):
            return ('lejos', 'Acerca la pieza al bloque montado.')
        ok, motivo = tab.evaluar(self.sel, self.ori, self.flotante)
        return ('encaja', '') if ok else ('noencaja', motivo)
    def encajar(self):
        """Intenta colocar la pieza flotante donde esta. (ok, motivo, completada_ahora)."""
        if self.flotante is None:
            return False, 'Primero pasa una pieza al tablero.', False
        ok, motivo, nuevo = self.colocar(self.flotante)
        if ok:
            self.flotante = None
        return ok, motivo, nuevo
    def rotar(self, eje, sentido):
        self.ori = ROT_INDICE[multiplicar(rot_eje(eje, sentido), ROTS[self.ori])]
    def rotar_vertice(self, v):
        """Gira la pieza seleccionada desde un vertice (signos +-1): 120 grados en el sentido de las agujas del reloj visto desde el vertice."""
        from flechas import rotacion_vertice
        self.ori = ROT_INDICE[multiplicar(rotacion_vertice(tuple(v)), ROTS[self.ori])]
    def puede_mover(self, dx, dy, dz):
        if self.flotante is None:
            return False
        c = (self.flotante[0] + dx, self.flotante[1] + dy, self.flotante[2] + dz)
        return self.tablero.dentro(c) and c not in self.tablero.celdas
    def colocar(self, celda):
        """(ok, motivo, completada_ahora)."""
        if self.sel is None:
            return False, 'Elige primero una pieza de la bandeja.', False
        ok, motivo = self.tablero.colocar(self.sel, self.ori, celda)
        if not ok:
            return False, motivo, False
        self.movimientos[self.nivel] += 1
        self.sel = None; self.flotante = None
        hecho, _ = self.tablero.completa(self.dims())
        nuevo = hecho and self.nivel not in self.completados
        if hecho:
            self.completados.add(self.nivel)
        return True, '', nuevo
    def quitar(self, celda):
        r = self.tablero.quitar(celda)
        if r:
            self.sel, self.ori = r; self.flotante = None
            self.completados.discard(self.nivel)
        return bool(r)
    def girar_bloque(self, eje):
        """Gira 90 grados todo el bloque de piezas colocadas. Si la pieza flotante queda dentro del bloque, se aparta."""
        if not self.tablero.girar_bloque(eje, -1):      # sentido de las agujas del reloj visto desde el lado positivo del eje
            return False
        if self.flotante is not None and self.flotante in self.tablero.celdas:
            self.flotante = self._celda_inicial()
        self.completados.discard(self.nivel)
        hecho, _ = self.tablero.completa(self.dims())
        if hecho:
            self.completados.add(self.nivel)
        return True
    def cambiar_nivel(self, nivel):
        if nivel in self.tableros:
            self.nivel = nivel; self.sel = None; self.flotante = None
    def poner_ocultar_sobrantes(self, activa):
        self.ocultar_sobrantes = bool(activa)
        if self.sel is not None and self.sel not in self.visibles():
            self.sel = None; self.flotante = None
    def reiniciar(self):
        self.tablero.celdas.clear(); self.movimientos[self.nivel] = 0
        self.completados.discard(self.nivel); self.sel = None; self.flotante = None
    # --- sesion
    def a_dict(self):
        return {'version': 1, 'diseno': self.datos.get('diseno', 1), 'nivel': self.nivel, 'ocultar_sobrantes': self.ocultar_sobrantes,
                'movimientos': self.movimientos, 'completados': sorted(self.completados),
                'tableros': {n: t.a_lista() for n, t in self.tableros.items()}}
    def de_dict(self, d):
        """Carga una sesion. Si se guardo con otro juego de piezas, no se carga (las piezas ya no serian las mismas)."""
        if d.get('diseno', 1) != self.datos.get('diseno', 1):
            return False
        for n, lista in d.get('tableros', {}).items():
            if n in self.tableros:
                self.tableros[n].de_lista(lista)
        for n, v in d.get('movimientos', {}).items():
            if n in self.movimientos:
                self.movimientos[n] = int(v)
        self.completados = {n for n in d.get('completados', []) if n in self.tableros}
        self.ocultar_sobrantes = bool(d.get('ocultar_sobrantes', d.get('ayuda', False)))
        self.nivel = d.get('nivel', ORDEN[0]) if d.get('nivel') in self.tableros else ORDEN[0]
        self.sel = None; self.flotante = None
