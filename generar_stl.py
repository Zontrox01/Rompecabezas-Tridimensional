"""Genera un archivo STL por cada pieza del rompecabezas, listo para laminar (slicer) e imprimir en 3D.

Uso:
    python generar_stl.py                      # medidas por defecto, carpeta stl/
    python generar_stl.py --lado 30 --holgura 0.25 --salida mis_stl

Todas las medidas son milimetros. Cada pieza sale ya orientada para imprimir: una cara lisa (o con agujeros)
apoyada en la cama y los tetones hacia arriba o de lado, sin necesidad de soportes en la mayoria de las piezas.
"""
import argparse, math, os, struct, sys
from modelo import cargar, RED, CARAS, ROTS, aplicar, NOMBRE_CARA

# (u, v) de cada cara: u x v = normal exterior, para recorrer la cara en sentido antihorario visto desde fuera
EJES_CARA = {(1, 0, 0): ((0, 1, 0), (0, 0, 1)), (-1, 0, 0): ((0, 0, 1), (0, 1, 0)),
             (0, 1, 0): ((0, 0, 1), (1, 0, 0)), (0, -1, 0): ((1, 0, 0), (0, 0, 1)),
             (0, 0, 1): ((1, 0, 0), (0, 1, 0)), (0, 0, -1): ((0, 1, 0), (1, 0, 0))}
EPS = 1e-9

class Medidas:
    def __init__(self, lado=30.0, radio_tetón=2.7, largo_tetón=3.0, holgura=0.2, prof_extra=0.4, segmentos=32, desplazamiento=None):
        self.lado, self.rt, self.lt, self.holgura, self.extra, self.n = lado, radio_tetón, largo_tetón, holgura, prof_extra, segmentos
        self.rh = radio_tetón + holgura                 # radio del agujero
        self.ph = largo_tetón + prof_extra              # profundidad del agujero
        self.desp_auto = desplazamiento is None
        self.desp = desplazamiento if desplazamiento is not None else 0.25 * lado     # separacion de cada tetón al centro de la cara
    def a_dict(self):
        return {'lado': self.lado, 'radio_teton': self.rt, 'largo_teton': self.lt, 'holgura': self.holgura, 'prof_extra': self.extra,
                'segmentos': self.n, 'desplazamiento_auto': self.desp_auto, 'desplazamiento': self.desp}
    @staticmethod
    def de_dict(d):
        """Medidas a partir de un diccionario (los datos que falten toman el valor por defecto)."""
        base = Medidas().a_dict(); base.update({k: v for k, v in (d or {}).items() if k in base})
        return Medidas(float(base['lado']), float(base['radio_teton']), float(base['largo_teton']), float(base['holgura']),
                       float(base['prof_extra']), int(base['segmentos']), None if base['desplazamiento_auto'] else float(base['desplazamiento']))
    def errores(self):
        """Problemas que impiden construir una pieza valida (con ellos no se puede generar la malla)."""
        e = []; h = self.lado / 2
        if self.lado < 10 or self.rt <= 0 or self.lt <= 0 or self.holgura < 0 or self.extra <= 0 or self.n < 8:
            e.append('Alguna medida no es válida (el lado, el radio y el largo del tetón y la profundidad extra deben ser positivos).')
        if self.desp + self.rh > h - 0.3:
            e.append('Los tetones y los agujeros se salen de la cara: reduce la separación al centro o el radio, o aumenta el lado.')
        if 2 * math.sqrt(2) * self.desp < 2 * self.rh + 0.3:
            e.append('Los dos tetones (o los dos agujeros) de una cara se tocan: aumenta la separación al centro o reduce el radio.')
        if self.ph > h - 0.5:
            e.append('Los agujeros de caras opuestas se tocan: reduce el largo del tetón o la profundidad extra, o aumenta el lado.')
        if self.pared_agujeros() < 0.1:
            e.append('Los agujeros de caras contiguas se cortan entre sí: reduce la profundidad, el radio o la separación al centro, o aumenta el lado.')
        return e
    def pared_agujeros(self):
        """Pared (mm) que queda entre los agujeros de dos caras contiguas."""
        return (self.lado / 2 - self.ph) - (self.desp + self.rh)
    def avisos(self):
        return self.comprobar()
    def comprobar(self):
        """Avisos si las medidas no son razonables."""
        av = []; h = self.lado / 2
        if h - (self.desp + self.rh) < 1.5:
            av.append('Los agujeros quedan a menos de 1,5 mm del borde de la cara: aumenta el lado o reduce el radio.')
        if self.extra < 0.2:
            av.append('La profundidad extra de los agujeros debe ser de al menos 0,2 mm para que las piezas asienten.')
        if self.holgura < 0.05:
            av.append('La holgura es muy pequena: las piezas probablemente no encajaran.')
        if self.ph > h - 2.0:
            av.append('Los agujeros son demasiado profundos para este lado.')
        # entre los agujeros de dos caras contiguas queda una pared: debe tener al menos 1 mm
        pared = (h - self.ph) - (self.desp + self.rh)
        if pared < 1.0:
            av.append('La pared entre los agujeros de caras contiguas queda de solo %.2f mm (minimo 1 mm): acorta los tetones o el agujero.' % pared)
        return av

def distancia_segmentos(s1, s2):
    """Distancia minima entre dos segmentos 3D ((x,y,z),(x,y,z))."""
    p1, q1 = s1; p2, q2 = s2
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    c, b = dot(d1, r), dot(d1, d2); den = a * e - b * b
    sc = min(1.0, max(0.0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
    tc = (b * sc + f) / e
    if tc < 0: tc, sc = 0.0, min(1.0, max(0.0, -c / a))
    elif tc > 1: tc, sc = 1.0, min(1.0, max(0.0, (b - c) / a))
    c1 = tuple(p1[i] + d1[i] * sc for i in range(3)); c2 = tuple(p2[i] + d2[i] * tc for i in range(3))
    return math.sqrt(sum((c1[i] - c2[i]) ** 2 for i in range(3)))

# ---------------------------------------------------------------- geometria 2D
def area2(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def cruza(p1, p2, p3, p4):
    d1, d2, d3, d4 = area2(p3, p4, p1), area2(p3, p4, p2), area2(p1, p2, p3), area2(p1, p2, p4)
    return ((d1 > EPS and d2 < -EPS) or (d1 < -EPS and d2 > EPS)) and ((d3 > EPS and d4 < -EPS) or (d3 < -EPS and d4 > EPS))
def dentro_poligono(p, poly):
    c = False; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c

def triangular(exterior, huecos):
    """Triangula un poligono (antihorario) con huecos (horarios). Devuelve triangulos de puntos 2D, antihorarios."""
    poly = list(exterior)
    pendientes = list(huecos)
    for hueco in sorted(huecos, key=lambda h: -max(p[0] for p in h)):
        pendientes.remove(hueco)
        mi = max(range(len(hueco)), key=lambda i: hueco[i][0]); M = hueco[mi]
        orden = sorted(range(len(poly)), key=lambda i: (poly[i][0] - M[0]) ** 2 + (poly[i][1] - M[1]) ** 2)
        elegido = None
        for vi in orden:
            V = poly[vi]; ok = True
            aristas = [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
            for h in [hueco] + pendientes:
                aristas += [(h[i], h[(i + 1) % len(h)]) for i in range(len(h))]
            for a, b in aristas:
                if cruza(M, V, a, b): ok = False; break
            if not ok: continue
            mid = ((M[0] + V[0]) / 2, (M[1] + V[1]) / 2)
            if not dentro_poligono(mid, poly) or any(dentro_poligono(mid, h) for h in [hueco] + pendientes): continue
            elegido = vi; break
        if elegido is None: raise RuntimeError('no se pudo unir un hueco al contorno')
        vi = elegido
        poly = poly[:vi + 1] + hueco[mi:] + hueco[:mi] + [hueco[mi], poly[vi]] + poly[vi + 1:]
    # recorte de orejas
    idx = list(range(len(poly))); tris = []
    def es_oreja(k, estricto):
        a, b, c = poly[idx[k - 1]], poly[idx[k]], poly[idx[(k + 1) % len(idx)]]
        if area2(a, b, c) <= EPS: return False
        for j in idx:
            q = poly[j]
            if q == a or q == b or q == c: continue
            d1, d2, d3 = area2(q, a, b), area2(q, b, c), area2(q, c, a)
            if estricto:
                if d1 > EPS and d2 > EPS and d3 > EPS: return False
            elif d1 >= -EPS and d2 >= -EPS and d3 >= -EPS: return False
        return True
    while len(idx) > 3:
        for estricto in (False, True):
            k = next((k for k in range(len(idx)) if es_oreja(k, estricto)), None)
            if k is not None: break
        if k is None:                       # vertice degenerado (colineal): se elimina sin triangulo
            k = next((k for k in range(len(idx)) if abs(area2(poly[idx[k - 1]], poly[idx[k]], poly[idx[(k + 1) % len(idx)]])) <= EPS), None)
            if k is None: raise RuntimeError('triangulacion fallida')
            del idx[k]; continue
        tris.append((poly[idx[k - 1]], poly[idx[k]], poly[idx[(k + 1) % len(idx)]])); del idx[k]
    if abs(area2(*[poly[i] for i in idx])) > EPS: tris.append(tuple(poly[i] for i in idx))
    return tris

# ---------------------------------------------------------------- malla 3D
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cruz3(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

class Malla:
    def __init__(self): self.v = []; self.idx = {}; self.t = []
    def vert(self, p):
        k = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
        if k not in self.idx: self.idx[k] = len(self.v); self.v.append(k)
        return self.idx[k]
    def tri(self, a, b, c, normal):
        if dot(cruz3(sub(b, a), sub(c, a)), normal) < 0: b, c = c, b
        ia, ib, ic = self.vert(a), self.vert(b), self.vert(c)
        if len({ia, ib, ic}) == 3: self.t.append((ia, ib, ic))
    def volumen(self):
        s = 0.0
        for ia, ib, ic in self.t:
            a, b, c = self.v[ia], self.v[ib], self.v[ic]; s += dot(a, cruz3(b, c))
        return s / 6.0
    def cerrada(self):
        """Cada arista debe aparecer exactamente dos veces, una en cada sentido."""
        from collections import Counter
        c = Counter()
        for ia, ib, ic in self.t:
            for a, b in ((ia, ib), (ib, ic), (ic, ia)): c[(a, b)] += 1
        return all(n == 1 and c.get((b, a), 0) == 1 for (a, b), n in c.items())

def caracteristicas(pieza, m):
    """Tetones y agujeros de una pieza: lista de dict(normal, tipo 'P'/'H', centros=[(cu, cv), ...]) en el marco local de la pieza."""
    out = []
    for c in CARAS:
        n = RED[c][0]; k, linea = pieza.local[n]
        if k == 'S': continue
        u, v = EJES_CARA[n]
        off = [m.desp * co for co in linea]                       # la diagonal tiene componentes 0 / +-1
        cu, cv = dot(off, u), dot(off, v)
        out.append({'cara': c, 'normal': n, 'tipo': k, 'centros': [(cu, cv), (-cu, -cv)]})
    return out

def construir(pieza, m):
    """Malla cerrada de la pieza (cubo con tetones y agujeros) en su marco local, centrada en el origen."""
    mesh = Malla(); h = m.lado / 2
    caras = {tuple(c['normal']): c for c in caracteristicas(pieza, m)}
    for n, (u, v) in EJES_CARA.items():
        f = caras.get(n)
        P = lambda x, y, z=0.0: tuple(h * n[i] + x * u[i] + y * v[i] + z * n[i] for i in range(3))
        cuadrado = [(-h, -h), (h, -h), (h, h), (-h, h)]
        huecos = []; anillos = []
        if f:
            rho = m.rt if f['tipo'] == 'P' else m.rh
            for cu, cv in f['centros']:
                ang = [2 * math.pi * i / m.n for i in range(m.n)]
                anillo = [(cu + rho * math.cos(a), cv + rho * math.sin(a)) for a in ang]
                anillos.append(((cu, cv), anillo, ang)); huecos.append(list(reversed(anillo)))
        for a, b, c in triangular(cuadrado, huecos):
            mesh.tri(P(*a), P(*b), P(*c), n)
        for (cu, cv), anillo, ang in anillos:
            z = m.lt if f['tipo'] == 'P' else -m.ph
            centro_cara, centro_fondo = P(cu, cv), P(cu, cv, z)
            for i in range(m.n):
                j = (i + 1) % m.n
                a0, a1 = P(*anillo[i]), P(*anillo[j]); b0, b1 = P(*anillo[i], z), P(*anillo[j], z)
                am = (ang[i] + (ang[j] if j else 2 * math.pi)) / 2
                radial = tuple(math.cos(am) * u[k] + math.sin(am) * v[k] for k in range(3))
                if f['tipo'] == 'H': radial = tuple(-r for r in radial)
                mesh.tri(a0, a1, b1, radial); mesh.tri(a0, b1, b0, radial)
                mesh.tri(centro_fondo, b0, b1, n)               # tapa del tetón / fondo del agujero (normal hacia +n)
    return mesh

def volumen_esperado(pieza, m):
    caras = caracteristicas(pieza, m)
    seg = 0.5 * m.n * math.sin(2 * math.pi / m.n)
    return m.lado ** 3 + sum(len(c['centros']) * seg * (m.rt ** 2 * m.lt if c['tipo'] == 'P' else -m.rh ** 2 * m.ph) for c in caras)

# ---------------------------------------------------------------- orientacion de impresion
def mejor_orientacion(pieza):
    """Rotacion (de las 24) que apoya en la cama la mejor cara. Devuelve (R, cara_en_la_cama, puntuacion)."""
    mejor = None
    for c in CARAS:
        nc = RED[c][0]
        R = next(R for R in ROTS if aplicar(R, nc) == (0, 0, -1))
        pen = 0.0
        for cc in CARAS:
            n = RED[cc][0]; k = pieza.local[n][0]; w = aplicar(R, n)
            if w == (0, 0, -1): pen += {'S': 0.0, 'H': 0.5, 'P': 100.0}[k]
            elif w == (0, 0, 1): pen += 0.0
            else: pen += {'S': 0.0, 'H': 0.2, 'P': 1.0}[k]
        if mejor is None or pen < mejor[2] - 1e-9: mejor = (R, c, pen)
    return mejor

def girar_y_apoyar(mesh, R):
    vs = [aplicar(R, v) for v in mesh.v]
    zmin = min(v[2] for v in vs); cx = (min(v[0] for v in vs) + max(v[0] for v in vs)) / 2; cy = (min(v[1] for v in vs) + max(v[1] for v in vs)) / 2
    return [(v[0] - cx, v[1] - cy, v[2] - zmin) for v in vs]

def escribir_stl(ruta, vertices, triangulos, nombre):
    with open(ruta, 'wb') as f:
        f.write(nombre.encode('ascii', 'replace')[:80].ljust(80, b' '))
        f.write(struct.pack('<I', len(triangulos)))
        for ia, ib, ic in triangulos:
            a, b, c = vertices[ia], vertices[ib], vertices[ic]
            n = cruz3(sub(b, a), sub(c, a)); l = math.sqrt(dot(n, n)) or 1.0
            f.write(struct.pack('<12fH', n[0] / l, n[1] / l, n[2] / l, *a, *b, *c, 0))

def bloque_prueba(tipo, m, lado=24.0):
    """Bloque pequeno de prueba de ajuste: una cara con 2 tetones o con 2 agujeros, el resto liso (cara +z hacia arriba)."""
    from modelo import Pieza
    simbolo = 'A' if tipo == 'tetones' else 'T'
    caras = {c: 'S' for c in CARAS}; caras['c5'] = simbolo
    mm = Medidas(lado, m.rt, m.lt, m.holgura, m.extra, m.n, desplazamiento=m.desp)
    pz = Pieza('prueba', 'prueba', caras)
    return construir(pz, mm), pz

def generar_todo(m, carpeta, piezas=None, progreso=None):
    """Genera los 27 archivos STL de las piezas y los 2 bloques de prueba de ajuste en `carpeta` (se crea si no existe).
    progreso(hecho, total, nombre_de_archivo) se llama despues de escribir cada archivo. Devuelve la lista de rutas escritas."""
    errores = m.errores()
    if errores:
        raise ValueError(' '.join(errores))
    if piezas is None:
        piezas, _ = cargar()
    os.makedirs(carpeta, exist_ok=True)
    orden = sorted(piezas, key=lambda i: piezas[i].numero)
    total = len(orden) + 2; rutas = []
    for k, pid in enumerate(orden, 1):
        pz = piezas[pid]; mesh = construir(pz, m)
        assert mesh.cerrada(), pz.nombre
        assert abs(mesh.volumen() - volumen_esperado(pz, m)) < 1e-3 * m.lado ** 3, pz.nombre
        R, cara, pen = mejor_orientacion(pz)
        nombre = '%s.stl' % pz.nombre.replace('.', '_')
        ruta = os.path.join(carpeta, nombre)
        escribir_stl(ruta, girar_y_apoyar(mesh, R), mesh.t, 'Rompecabezas ' + pz.nombre)
        rutas.append(ruta)
        if progreso: progreso(k, total, nombre)
    for k, tipo in enumerate(('tetones', 'agujeros')):
        mesh, pz = bloque_prueba(tipo, m)
        R = next(R for R in ROTS if aplicar(R, (0, 0, 1)) == (0, 0, 1))        # la cara con tetones/agujeros queda arriba
        nombre = 'prueba_ajuste_%s.stl' % tipo
        ruta = os.path.join(carpeta, nombre)
        escribir_stl(ruta, girar_y_apoyar(mesh, R), mesh.t, 'Prueba ' + tipo)
        rutas.append(ruta)
        if progreso: progreso(len(orden) + k + 1, total, nombre)
    return rutas

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lado', type=float, default=30.0, help='lado del cubo en mm (por defecto 30)')
    ap.add_argument('--radio-teton', type=float, default=2.7, help='radio del tetón en mm (por defecto 2,7)')
    ap.add_argument('--largo-teton', type=float, default=3.0, help='largo del tetón en mm (por defecto 3)')
    ap.add_argument('--holgura', type=float, default=0.2, help='holgura por lado entre tetón y agujero en mm (por defecto 0,2)')
    ap.add_argument('--salida', default='stl', help='carpeta de salida (por defecto stl)')
    a = ap.parse_args(argv)
    m = Medidas(a.lado, a.radio_teton, a.largo_teton, a.holgura)
    for aviso in m.comprobar(): print('AVISO:', aviso)
    print('Lado %.1f mm · tetón: radio %.2f, largo %.2f · agujero: radio %.2f, profundidad %.2f' % (m.lado, m.rt, m.lt, m.rh, m.ph))
    piezas, _ = cargar()
    rutas = generar_todo(m, a.salida, piezas, lambda k, n, nombre: print('%2d/%d %s' % (k, n, nombre)))
    print('Listo: %d archivos en %s/' % (len(rutas), a.salida))

if __name__ == '__main__':
    main()
