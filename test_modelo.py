"""Pruebas sin interfaz: python test_modelo.py"""
import json
from modelo import *

def prueba_pares_alineados():
    # dos cubos con la misma orientacion: A con T y C con G deben encajar en los tres ejes
    pares = [('c4', 'c3'), ('c3', 'c4'), ('c1', 'c2'), ('c2', 'c1'), ('c5', 'c6'), ('c6', 'c5')]
    for a, b in pares:
        assert compatibles(cara_fisica(a, 'A'), cara_fisica(b, 'T')), (a, b, 'A-T')
        assert compatibles(cara_fisica(a, 'C'), cara_fisica(b, 'G')), (a, b, 'C-G')
        assert not compatibles(cara_fisica(a, 'A'), cara_fisica(b, 'G')), (a, b, 'A-G')
        assert not compatibles(cara_fisica(a, 'C'), cara_fisica(b, 'T')), (a, b, 'C-T')
    print('A-T y C-G encajan con la misma orientacion: OK')

def prueba_piezas():
    piezas, datos = cargar()
    assert len(piezas) == 27
    cuenta = {}
    for p in piezas.values():
        lisas = sum(1 for c in CARAS if p.caras[c] == 'S')
        cuenta[p.tipo] = cuenta.get(p.tipo, 0) + 1
        assert lisas == {'centro': 0, 'cara': 1, 'arista': 2, 'esquina': 3}[p.tipo]
    assert cuenta == {'centro': 1, 'cara': 6, 'arista': 12, 'esquina': 8}, cuenta
    assert len({tuple(p.caras[c] for c in CARAS) for p in piezas.values()}) == 27
    print('27 piezas, tipos 1/6/12/8: OK')
    return piezas, datos

def prueba_niveles(piezas, datos):
    for nombre, niv in datos['niveles'].items():
        t = Tablero(piezas, 5)
        for pid, c, ri in niv['solucion']:
            c = (c[0] + 1, c[1] + 1, c[2] + 1)
            ok, m = t.colocar(pid, ri, c)
            assert ok, (nombre, pid, c, m)
        ok, m = t.completa(tuple(niv['dims']))
        assert ok, (nombre, m)
        # sesion: guardar y cargar
        t2 = Tablero(piezas, 5); t2.de_lista(json.loads(json.dumps(t.a_lista())))
        assert t2.celdas == t.celdas
        print('nivel', nombre, 'completo y sesion guardable: OK')

def prueba_rechazos(piezas, datos):
    niv = datos['niveles']['2x2x2']; sol = niv['solucion']
    t = Tablero(piezas, 5)
    pid, c, ri = sol[0]; assert t.colocar(pid, ri, (2, 2, 2))[0]
    pid2, c2, ri2 = sol[1]
    d = tuple(c2[i] - c[i] for i in range(3))
    destino = (2 + d[0], 2 + d[1], 2 + d[2])
    ok_bien = t.evaluar(pid2, ri2, destino)[0]
    malos = [r for r in range(24) if not t.evaluar(pid2, r, destino)[0]]
    assert ok_bien and malos, 'debe haber orientaciones que no encajan'
    assert not t.evaluar(pid2, ri2, (4, 4, 4))[0], 'sin vecino'
    assert not t.evaluar(pid2, ri2, (2, 2, 2))[0], 'ocupada'
    print('rechazos de colocaciones incorrectas: OK (%d de 24 orientaciones no encajan)' % len(malos))

def prueba_numeros_en_caras():
    # el numero de cada cara se lee derecho desde fuera: derecha x arriba = normal, tambien con la pieza girada
    for c in CARAS:
        n, r, u = RED[c]
        cruz = (r[1] * u[2] - r[2] * u[1], r[2] * u[0] - r[0] * u[2], r[0] * u[1] - r[1] * u[0])
        assert cruz == n, c
        for R in ROTS:
            n2, r2, u2 = aplicar(R, n), aplicar(R, r), aplicar(R, u)
            assert (r2[1] * u2[2] - r2[2] * u2[1], r2[2] * u2[0] - r2[0] * u2[2], r2[0] * u2[1] - r2[1] * u2[0]) == n2
    print('numeros serigrafiados legibles en las seis caras: OK')

def prueba_nombres(piezas):
    esperado = {}
    for k in range(8): esperado['P%02d' % (20 + k)] = '%02d.Esquina.%02d' % (k + 1, k + 1)
    for k in range(12): esperado['P%02d' % (8 + k)] = '%02d.Arista.%02d' % (9 + k, k + 1)
    for k in range(6): esperado['P%02d' % (2 + k)] = '%02d.Cara.%02d' % (21 + k, k + 1)
    esperado['P01'] = '27.Centro.01'
    assert {pid: p.nombre for pid, p in piezas.items()} == esperado
    assert all(p.numero_txt == p.nombre[:2] for p in piezas.values())
    print('nombres de las piezas para el usuario (01.Esquina.01 ... 27.Centro.01): OK')

if __name__ == '__main__':
    prueba_pares_alineados()
    piezas, datos = prueba_piezas()
    prueba_niveles(piezas, datos)
    prueba_rechazos(piezas, datos)
    prueba_nombres(piezas)
    prueba_numeros_en_caras()
    print('TODO OK')
