"""Pruebas del giro del bloque y de los iconos: python test_giros.py"""
from modelo import *
from partida import *
from giros import *

def montar(p, nivel='2x2x2', hasta=None):
    p.cambiar_nivel(nivel); sol = p.niveles[nivel]['solucion']; base = sol[0][1]
    for pid, c, ri in sol[:hasta]:
        p.seleccionar(pid); p.ori = ri
        ok, m, _ = p.colocar(tuple(3 + c[i] - base[i] for i in range(3))); assert ok, m

def prueba_cuatro_giros():
    for nivel in ('2x2x2', '3x2x2', '3x3x3'):
        for eje in range(3):
            p = Partida(); montar(p, nivel); t = p.tablero; antes = dict(t.celdas)
            assert t.completa(p.dims())[0]
            for k in range(4):
                assert p.girar_bloque(eje)
                assert t.uniones_validas() and len(t.celdas) == len(antes)
                assert all(t.dentro(c) for c in t.celdas)
                assert t.completa(p.dims())[0], (nivel, eje, k)          # girado el bloque entero, la figura sigue completa
            # tras cuatro giros de 90 grados vuelve a estar igual
            assert t.celdas == antes, (nivel, eje)
    print('girar el bloque 4 veces lo deja igual, las uniones y la figura completa se conservan (3 ejes, 3 niveles): OK')

def prueba_sentido_horario():
    """El giro del bloque es en el sentido de las agujas del reloj visto desde el lado positivo del eje (y -> -z alrededor de X)."""
    piezas, datos = cargar(); pid = sorted(piezas)[0]
    esperado = {0: ((0, 1, 0), (0, 0, -1)), 1: ((0, 0, 1), (-1, 0, 0)), 2: ((1, 0, 0), (0, -1, 0))}    # eje: (direccion, direccion girada)
    for eje in range(3):
        t = Tablero(piezas, 7); a, b = (3, 3, 3), tuple(3 + esperado[eje][0][i] for i in range(3))
        t.celdas[a] = (sorted(piezas)[0], 0); t.celdas[b] = (sorted(piezas)[1], 0)
        antes = tuple(b[i] - a[i] for i in range(3))
        assert t.girar_bloque(eje, -1)
        (ca, _), (cb, _) = [(c, v) for c, v in t.celdas.items() if v[0] == sorted(piezas)[0]][0], [(c, v) for c, v in t.celdas.items() if v[0] == sorted(piezas)[1]][0]
        despues = tuple(cb[i] - ca[i] for i in range(3))
        assert antes == esperado[eje][0] and despues == esperado[eje][1], (eje, antes, despues)
    # y la partida usa ese mismo sentido
    p = Partida(); montar(p, '2x2x2', hasta=2); celdas0 = dict(p.tablero.celdas)
    q = Tablero(piezas, 7); q.celdas = dict(celdas0); q.girar_bloque(0, -1)
    assert p.girar_bloque(0) and p.tablero.celdas == q.celdas
    print('giro del bloque en el sentido de las agujas del reloj (visto desde +X, +Y y +Z): OK')

def prueba_gira_de_verdad():
    p = Partida(); montar(p, '3x2x2'); t = p.tablero
    dims = lambda: tuple(max(c[i] for c in t.celdas) - min(c[i] for c in t.celdas) + 1 for i in range(3))
    assert dims() in ((3, 2, 2), (2, 3, 2), (2, 2, 3))
    d0 = dims(); eje_largo = d0.index(3)
    p.girar_bloque((eje_largo + 1) % 3)          # un giro alrededor de un eje perpendicular al largo cambia la direccion del largo
    assert dims().index(3) != eje_largo
    print('el giro cambia la orientacion del bloque: OK')

def prueba_flotante_apartada():
    p = Partida(); montar(p, '2x2x2', hasta=4); t = p.tablero
    pid = next(x for x in p.piezas if x not in p.colocadas()); p.seleccionar(pid); p.pasar_al_tablero()
    for eje in range(3):
        for _ in range(4):
            p.girar_bloque(eje)
            assert p.flotante not in t.celdas
    print('la pieza flotante nunca queda dentro del bloque al girarlo: OK')

def prueba_vacio_y_centrado():
    p = Partida(); assert p.girar_bloque(0) is False
    montar(p, '3x3x3'); t = p.tablero
    centro = lambda: [(min(c[i] for c in t.celdas) + max(c[i] for c in t.celdas)) / 2 for i in range(3)]
    c0 = centro()
    for eje in range(3):
        p.girar_bloque(eje); c1 = centro()
        assert all(abs(c1[i] - c0[i]) <= 1.0 for i in range(3)), (eje, c0, c1)
    print('tablero vacio: no hace nada; el bloque se queda a menos de una celda de donde estaba: OK')

def prueba_iconos():
    assert [eje_en(zx + LADO // 2, zy + LADO // 2) for zx, zy, w, h in ZONAS] == [0, 1, 2]
    assert eje_en(0, 0) is None and eje_en(700, 400) is None
    assert eje_en(ZONAS[0][0] + LADO + 1, ZONAS[0][1] + LADO + 1) is None
    # no se solapan
    for i in range(3):
        for j in range(i + 1, 3):
            a, b = ZONAS[i], ZONAS[j]; assert a[0] + a[2] <= b[0]
    print('iconos de giro: tres zonas separadas en la esquina superior izquierda: OK')

if __name__ == '__main__':
    prueba_cuatro_giros(); prueba_sentido_horario(); prueba_gira_de_verdad(); prueba_flotante_apartada(); prueba_vacio_y_centrado(); prueba_iconos()
    print('TODO OK')
