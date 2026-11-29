"""Modelo del rompecabezas tridimensional (sin interfaz grafica).

Ejes del mundo: x = derecha, y = arriba, z = hacia el observador (delante).
Caras de cada pieza: c1 Arriba, c2 Abajo, c3 Izquierda, c4 Derecha, c5 Delante, c6 Detras.
Simbolos: S lisa, A/C tetones (2 en una diagonal), T/G agujeros.
"""
import itertools, json, math, os

def _rotaciones():
    out = []
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product([1, -1], repeat=3):
            M = [[0] * 3 for _ in range(3)]
            for i in range(3):
                M[i][perm[i]] = sg[i]
            det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                   - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                   + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
            if det == 1:
                out.append(tuple(tuple(r) for r in M))
    return out

ROTS = _rotaciones()                       # las 24 orientaciones posibles de un cubo
ROT_INDICE = {R: i for i, R in enumerate(ROTS)}
IDENTIDAD = ROTS[ROT_INDICE[((1, 0, 0), (0, 1, 0), (0, 0, 1))]] if ((1, 0, 0), (0, 1, 0), (0, 0, 1)) in ROT_INDICE else ROTS[0]
DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

def aplicar(R, v):
    return tuple(R[i][0] * v[0] + R[i][1] * v[1] + R[i][2] * v[2] for i in range(3))

def multiplicar(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))

def rot_eje(eje, sentido):
    """Giro de 90 grados alrededor de un eje del mundo (0=x,1=y,2=z). sentido = +1 / -1."""
    c, s = 0, sentido
    if eje == 0:
        M = ((1, 0, 0), (0, c, -s), (0, s, c))
    elif eje == 1:
        M = ((c, 0, s), (0, 1, 0), (-s, 0, c))
    else:
        M = ((c, -s, 0), (s, c, 0), (0, 0, 1))
    return M

def normalizar(v):
    for c in v:
        if c != 0:
            return tuple(-t for t in v) if c < 0 else tuple(v)

# cara -> (normal, derecha, arriba) en el despliegue en cruz (fila Izq-Del-Der-Det, Arriba sobre Delante, Abajo bajo Delante)
RED = {
    'c1': ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
    'c2': ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    'c3': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    'c4': ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    'c5': ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
    'c6': ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
}
NOMBRE_CARA = {'c1': 'Arriba', 'c2': 'Abajo', 'c3': 'Izquierda', 'c4': 'Derecha', 'c5': 'Delante', 'c6': 'Detrás'}
CARAS = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']

def cara_fisica(cara, simbolo):
    """(tipo, diagonal) fisicos de una cara: tipo 'S' lisa, 'P' tetones, 'H' agujeros."""
    if simbolo == 'S':
        return ('S', None)
    _, r, u = RED[cara]
    menos = normalizar(tuple(r[i] - u[i] for i in range(3)))   # arriba-izquierda -> abajo-derecha
    mas = normalizar(tuple(r[i] + u[i] for i in range(3)))     # arriba-derecha -> abajo-izquierda
    return {'A': ('P', menos), 'C': ('P', mas), 'T': ('H', mas), 'G': ('H', menos)}[simbolo]

def compatibles(a, b):
    """Dos caras enfrentadas se unen si una es tetones y la otra agujeros y la diagonal coincide."""
    return a[0] != 'S' and b[0] != 'S' and a[0] != b[0] and a[1] == b[1]

class Pieza:
    def __init__(self, id_, tipo, caras):
        self.id = id_
        self.tipo = tipo
        self.caras = dict(caras)            # c1..c6 -> simbolo
        local = {}
        for c in CARAS:
            local[RED[c][0]] = cara_fisica(c, self.caras[c])
        self.local = local                   # normal local -> (tipo, diagonal)
        self._ori = {}
    def orientada(self, ri):
        """dict direccion_del_mundo -> (tipo, diagonal) con la pieza en la orientacion ri (0..23)."""
        if ri not in self._ori:
            R = ROTS[ri]
            d = {}
            for n, (k, l) in self.local.items():
                d[aplicar(R, n)] = (k, normalizar(aplicar(R, l)) if l else None)
            self._ori[ri] = d
        return self._ori[ri]
    def lisas(self, ri):
        return frozenset(d for d, (k, _) in self.orientada(ri).items() if k == 'S')
    def cara_hacia(self, ri, direccion):
        """Que cara c1..c6 de la pieza apunta hacia una direccion del mundo."""
        R = ROTS[ri]
        for c in CARAS:
            if aplicar(R, RED[c][0]) == direccion:
                return c

ORDEN_TIPOS = ['esquina', 'arista', 'cara', 'centro']        # orden de la bandeja y de la numeracion

FIGURAS = {'2x2x2': (2, 2, 2), '3x2x2': (3, 2, 2), '3x3x2': (3, 3, 2), '3x3x3': (3, 3, 3)}

def cargar(ruta=None):
    ruta = ruta or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'piezas.json')
    with open(ruta, encoding='utf-8') as f:
        datos = json.load(f)
    piezas = {p['id']: Pieza(p['id'], p['tipo'], p['caras']) for p in datos['piezas']}
    # numeracion para el usuario: esquinas 01-08, aristas 09-20, caras 21-26 y centro 27; nombre p. ej. "09.Arista.01"
    orden = sorted(piezas, key=lambda i: (ORDEN_TIPOS.index(piezas[i].tipo), i))
    contador = {}
    for n, pid in enumerate(orden, 1):
        p = piezas[pid]
        contador[p.tipo] = contador.get(p.tipo, 0) + 1
        p.numero = n
        p.numero_txt = '%02d' % n
        p.nombre = '%02d.%s.%02d' % (n, p.tipo.capitalize(), contador[p.tipo])
    return piezas, datos

def vecino(celda, d):
    return (celda[0] + d[0], celda[1] + d[1], celda[2] + d[2])

class Tablero:
    """Zona de montaje de N x N x N celdas (7 por defecto). Las piezas solo entran si se unen de verdad con todos sus vecinos."""
    def __init__(self, piezas, n=7):
        self.piezas = piezas
        self.n = n
        self.celdas = {}                     # celda -> (id_pieza, orientacion)
    def dentro(self, c):
        return all(0 <= v < self.n for v in c)
    def evaluar(self, pid, ri, celda):
        """(ok, motivo). Evalua si la pieza, orientada como ri, puede entrar en la celda."""
        if not self.dentro(celda):
            return False, 'Fuera del tablero.'
        if celda in self.celdas:
            return False, 'La celda ya está ocupada.'
        o = self.piezas[pid].orientada(ri)
        hay = False
        for d in DIRS:
            v = vecino(celda, d)
            if v in self.celdas:
                hay = True
                pid2, ri2 = self.celdas[v]
                o2 = self.piezas[pid2].orientada(ri2)
                a, b = o[d], o2[(-d[0], -d[1], -d[2])]
                if not compatibles(a, b):
                    if a[0] == 'S' or b[0] == 'S':
                        return False, 'Una cara lisa no puede unirse a otra pieza.'
                    if a[0] == b[0]:
                        return False, 'Se enfrentan dos caras iguales (tetones con tetones o agujeros con agujeros).'
                    return False, 'La diagonal de los tetones no coincide con la de los agujeros.'
        if self.celdas and not hay:
            return False, 'La pieza debe unirse a alguna pieza ya colocada.'
        return True, ''
    def colocar(self, pid, ri, celda):
        ok, motivo = self.evaluar(pid, ri, celda)
        if ok:
            self.celdas[celda] = (pid, ri)
        return ok, motivo
    def quitar(self, celda):
        return self.celdas.pop(celda, None)
    def candidatas(self):
        """Celdas donde tiene sentido mostrar la pieza: vecinas de las ocupadas, o la celda central si el tablero esta vacio."""
        if not self.celdas:
            m = self.n // 2
            return [(m, m, m)]
        out = set()
        for c in self.celdas:
            for d in DIRS:
                v = vecino(c, d)
                if self.dentro(v) and v not in self.celdas:
                    out.add(v)
        return sorted(out)
    def completa(self, dims):
        """(ok, motivo): las piezas forman exactamente la figura (en cualquier orientacion) y todas las caras exteriores son lisas."""
        n = dims[0] * dims[1] * dims[2]
        if len(self.celdas) < n:
            return False, 'Faltan piezas.'
        if len(self.celdas) > n:
            return False, 'Sobran piezas.'
        mins = [min(c[i] for c in self.celdas) for i in range(3)]
        maxs = [max(c[i] for c in self.celdas) for i in range(3)]
        caja = sorted(maxs[i] - mins[i] + 1 for i in range(3))
        if caja != sorted(dims):
            return False, 'La forma no es la de la figura.'
        for c, (pid, ri) in self.celdas.items():
            o = self.piezas[pid].orientada(ri)
            for d in DIRS:
                if vecino(c, d) not in self.celdas and o[d][0] != 'S':
                    return False, 'Hay una cara con tetones o agujeros a la vista en el exterior.'
        return True, ''
    def girar_bloque(self, eje, sentido=1):
        """Gira 90 grados, todas juntas, las piezas colocadas alrededor de un eje del mundo (0=x, 1=y, 2=z).
        Las celdas y la orientacion de cada pieza giran a la vez, asi que las uniones se conservan. El giro es
        alrededor de una celda cercana al centro del bloque, que se recuerda mientras no se coloque ni se quite
        ninguna pieza: asi cuatro giros seguidos dejan el bloque exactamente donde estaba."""
        if not self.celdas:
            return False
        cs = list(self.celdas)
        if getattr(self, '_pivote', None) is None or self._firma != frozenset(cs):
            self._pivote = tuple(int(math.floor((min(c[i] for c in cs) + max(c[i] for c in cs)) / 2.0 + 0.5)) for i in range(3))
        pv = self._pivote
        R = rot_eje(eje, sentido)
        nuevo = {}
        for c, (pid, ri) in self.celdas.items():
            w = aplicar(R, tuple(c[i] - pv[i] for i in range(3)))
            nuevo[tuple(pv[i] + w[i] for i in range(3))] = (pid, ROT_INDICE[multiplicar(R, ROTS[ri])])
        # si el giro sacaria el bloque del tablero, se desplaza lo justo (y el pivote con el)
        ks = list(nuevo)
        desp = []
        for i in range(3):
            lo, hi = min(c[i] for c in ks), max(c[i] for c in ks)
            d = 0
            if lo < 0: d = -lo
            elif hi > self.n - 1: d = self.n - 1 - hi
            desp.append(d)
        self.celdas = {(c[0] + desp[0], c[1] + desp[1], c[2] + desp[2]): v for c, v in nuevo.items()}
        self._pivote = tuple(pv[i] + desp[i] for i in range(3)); self._firma = frozenset(self.celdas)
        return True
    def uniones_validas(self):
        """True si todas las piezas colocadas encajan con todas sus vecinas (se usa en las pruebas)."""
        for c, (pid, ri) in self.celdas.items():
            o = self.piezas[pid].orientada(ri)
            for d in DIRS:
                v = vecino(c, d)
                if v in self.celdas:
                    pid2, ri2 = self.celdas[v]
                    if not compatibles(o[d], self.piezas[pid2].orientada(ri2)[(-d[0], -d[1], -d[2])]):
                        return False
        return True
    def a_lista(self):
        return [[pid, list(c), ri] for c, (pid, ri) in sorted(self.celdas.items())]
    def de_lista(self, lista):
        self.celdas = {tuple(c): (pid, ri) for pid, c, ri in lista if pid in self.piezas}
