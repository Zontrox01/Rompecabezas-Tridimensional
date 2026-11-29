"""Pruebas de la pieza flotante y de las flechas de giro (sin pantalla): python test_flotante.py"""
from collections import deque
from modelo import *
from flechas import *
from partida import *
from modelo import ROT_INDICE

def prueba_flechas():
    # cada flecha apunta hacia donde va el centro de esa cara al girar 90 grados
    for n in DIRS:
        fl = flechas_cara(n)
        assert len(fl) == 4, (n, len(fl))
        for f in fl:
            R = rot_eje(f['eje'], f['sentido'])
            assert aplicar(R, n) == f['t'], (n, f)
            assert sum(a * b for a, b in zip(f['t'], n)) == 0         # la flecha esta en el plano de la cara
    assert len({(f['eje'], f['sentido']) for n in DIRS for f in flechas_cara(n)}) == 6
    # desde un punto de vista general se ven 3 caras y 12 flechas
    vis = flechas_visibles((5, 4, 6), (0, 0, 0))
    assert len({f['cara'] for f in vis}) == 3 and len(vis) == 12
    assert all(f['min'][i] < f['max'][i] for f in vis for i in range(3))
    # desde delante, de frente, se ve una sola cara
    assert len({f['cara'] for f in flechas_visibles((0, 0, 9), (0, 0, 0))}) == 1
    print('flechas de giro: OK')

def prueba_flechas_mover():
    fl = flechas_mover((0, 0, 0))
    assert len(fl) == 6 and len({f['d'] for f in fl}) == 6
    for f in fl:
        d = f['d']
        assert sum(abs(c) for c in d) == 1
        # la flecha esta junto a la cara (fuera del cubo) y apunta hacia fuera
        assert all(f['min'][i] >= -1.1 and f['max'][i] <= 1.1 for i in range(3))
        eje = [i for i in range(3) if d[i]][0]
        lado = f['min'][eje] if d[eje] > 0 else -f['max'][eje]
        assert lado >= 0.5, f
        assert tuple(f['fin'][i] - f['ini'][i] > 0 for i in range(3))[eje] == (d[eje] > 0)
    print('flechas de desplazamiento: OK')

def prueba_vertices():
    from flechas import rotacion_vertice, vertices, flechas_vertices
    X, Y = rot_eje(0, -1), rot_eje(1, -1)
    # el ejemplo del enunciado: desde el vertice +x+y+z, X -90 y despues Y -90 (en ese orden)
    assert rotacion_vertice((1, 1, 1)) == multiplicar(Y, X)
    for v in vertices():
        R = rotacion_vertice(v)
        assert R in ROT_INDICE and aplicar(R, v) == v                        # es una de las 24 y deja fijo el eje del vertice
        # tres giros de 120 grados dan una vuelta completa
        assert multiplicar(R, multiplicar(R, R)) == ((1, 0, 0), (0, 1, 0), (0, 0, 1)) and R != ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        # sentido horario visto desde el vertice: (p x Rp) . v < 0 para cualquier p perpendicular al eje
        for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            q = aplicar(R, p)
            if q == p: continue
            c = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
            assert sum(c[i] * v[i] for i in range(3)) < 0, (v, p)
    # cada vertice equivale a dos giros de 90 grados seguidos alrededor de dos ejes distintos (con el signo que toque en cada vertice)
    giros = [multiplicar(rot_eje(b, sb), rot_eje(a, sa)) for a in range(3) for b in range(3) if a != b for sa in (1, -1) for sb in (1, -1)]
    assert all(rotacion_vertice(v) in giros for v in vertices())
    # flechas circulares: se ven las de los vertices que miran a la camara y sus cajas no se pisan con las otras flechas
    vis = flechas_vertices((5, 4, 6), (0, 0, 0))
    assert len(vis) == 3 and all(sum(f['v'][i] * (5, 4, 6)[i] for i in range(3)) > 0 for f in vis)
    def cruzan(a, b): return all(a['min'][i] < b['max'][i] and b['min'][i] < a['max'][i] for i in range(3))
    otras = flechas_visibles((5, 4, 6), (0, 0, 0)) + flechas_mover((0, 0, 0))
    for fv in flechas_vertices((5, 4, 6), (0, 0, 0)):                                       # tablero
        for o in flechas_visibles((5, 4, 6), (0, 0, 0)) + flechas_mover((0, 0, 0)):
            assert not cruzan(fv, o), (fv['v'], o)
    for fv in flechas_vertices((5, 4, 6), (0, 0, 0), 1.1, dist=0.93):                       # ventana de pieza (zonas sin dibujar)
        for o in flechas_visibles((5, 4, 6), (0, 0, 0), 1.4):
            assert not cruzan(fv, o), (fv['v'], o)
    print('rotacion desde vertices: equivale a X -90 + Y -90 en (+,+,+), sentido horario, 8 vertices, zonas sin solaparse: OK')

def ir_a(p, destino):
    """Mueve la pieza flotante con p.mover_flotante siguiendo un camino libre."""
    ini = p.flotante; prev = {ini: None}; q = deque([ini])
    while q:
        c = q.popleft()
        if c == destino: break
        for d in DIRS:
            v = vecino(c, d)
            if v not in prev and p.tablero.dentro(v) and v not in p.tablero.celdas:
                prev[v] = c; q.append(v)
    assert destino in prev, 'sin camino'
    ruta = []; c = destino
    while prev[c] is not None: ruta.append(c); c = prev[c]
    for v in reversed(ruta):
        a = p.flotante; assert p.mover_flotante(v[0] - a[0], v[1] - a[1], v[2] - a[2])

def prueba_flujo():
    p = Partida()
    for nivel in ORDEN:
        p.cambiar_nivel(nivel)
        sol = p.niveles[nivel]['solucion']; base = sol[0][1]; hecho = False
        for k, (pid, c, ri) in enumerate(sol):
            destino = tuple(3 + c[i] - base[i] for i in range(3))
            assert p.seleccionar(pid)
            # la pieza se gira con las flechas hasta la orientacion buscada (siempre se llega con giros de 90 grados)
            for _ in range(8):
                if p.ori == ri: break
                for eje in range(3):
                    for s in (1, -1):
                        pass
                # busqueda en anchura de la secuencia de giros
                cola = deque([(p.ori, [])]); vistos = {p.ori}; seq = None
                while cola:
                    o, camino = cola.popleft()
                    if o == ri: seq = camino; break
                    for eje in range(3):
                        for s in (1, -1):
                            o2 = ROT_INDICE[multiplicar(rot_eje(eje, s), ROTS[o])]
                            if o2 not in vistos: vistos.add(o2); cola.append((o2, camino + [(eje, s)]))
                for eje, s in seq: p.rotar(eje, s)
            assert p.ori == ri and p.estado_flotante() is None
            assert p.pasar_al_tablero() and p.flotante is not None
            if k > 0:
                assert p.estado_flotante()[0] == 'lejos', 'debe empezar separada del bloque'
                assert all(max(abs(p.flotante[i] - o[i]) for i in range(3)) >= 2 for o in p.tablero.celdas)
            ir_a(p, destino)
            assert p.estado_flotante()[0] == 'encaja', (nivel, pid, p.estado_flotante())
            ok, motivo, hecho = p.encajar()
            assert ok and p.flotante is None and p.sel is None, motivo
        assert hecho and nivel in p.completados
        print('nivel', nivel, 'completado pasando cada pieza al tablero, girandola con flechas y encajandola: OK')
    # estados y limpieza
    q = Partida(); pid = sorted(q.piezas)[0]
    q.seleccionar(pid); q.pasar_al_tablero(); assert q.flotante == (3, 3, 3)
    assert q.mover_flotante(1, 0, 0) and q.flotante == (4, 3, 3)
    assert not q.mover_flotante(10, 0, 0)
    q.deseleccionar(); assert q.flotante is None and q.sel is None
    q.seleccionar(pid); q.pasar_al_tablero(); q.seleccionar(sorted(q.piezas)[1]); assert q.flotante is None
    print('movimiento, limites y limpieza de la pieza flotante: OK')

if __name__ == '__main__':
    prueba_flechas(); prueba_flechas_mover(); prueba_vertices(); prueba_flujo(); print('TODO OK')
