"""Pruebas de la partida sin pantalla: python test_partida.py"""
import json
from partida import *

def montar(p, nivel):
    p.cambiar_nivel(nivel)
    sol = p.niveles[nivel]['solucion']
    base = sol[0][1]; centro = (3, 3, 3)
    hecho = False
    for pid, c, ri in sol:
        celda = tuple(centro[i] + c[i] - base[i] for i in range(3))
        assert p.seleccionar(pid), pid
        p.ori = ri
        fan = dict(p.fantasmas())
        assert fan.get(celda) is True, (pid, celda)
        ok, motivo, hecho = p.colocar(celda)
        assert ok, motivo
    return hecho

def main():
    p = Partida()
    assert [p.n_cubos(n) for n in ORDEN] == [8, 12, 18, 27]
    assert [p.etiqueta_nivel(n) for n in ORDEN] == ['2x2x2 (8 piezas)', '2x2x3 (12 piezas)', '2x3x3 (18 piezas)', '3x3x3 (27 piezas)']
    for n in ORDEN:
        p.cambiar_nivel(n); p.poner_ocultar_sobrantes(True)
        assert len(p.visibles()) == p.n_cubos(n), (n, len(p.visibles()))
        p.poner_ocultar_sobrantes(False); assert len(p.visibles()) == 27
    for n in ORDEN:
        assert montar(p, n) is True, n
        assert n in p.completados
        print('nivel', n, 'completado jugando pieza a pieza: OK (%d movimientos)' % p.movimientos[n])
    # sesion: guardar y cargar
    d = json.loads(json.dumps(p.a_dict()))
    q = Partida(); q.de_dict(d)
    assert all(q.tableros[n].celdas == p.tableros[n].celdas for n in ORDEN) and q.completados == p.completados
    print('sesion guardada y cargada: OK')
    viejo = dict(d); viejo['diseno'] = 99
    r = Partida(); assert r.de_dict(viejo) is False and not any(t.celdas for t in r.tableros.values())
    print('sesion de otro juego de piezas: se ignora: OK')
    # quitar una pieza devuelve la pieza a la bandeja con su orientacion y descompleta el nivel
    q.cambiar_nivel('2x2x2'); celda = next(iter(q.tablero.celdas)); pid, ri = q.tablero.celdas[celda]
    assert q.quitar(celda) and q.sel == pid and q.ori == ri and '2x2x2' not in q.completados
    assert pid not in q.colocadas()
    # una colocacion incorrecta se rechaza con motivo
    q.cambiar_nivel('2x2x2'); q.seleccionar(pid)
    malas = [r for r in range(24) if not q.tablero.evaluar(pid, r, celda)[0]]
    assert malas; q.ori = malas[0]; ok, motivo, _ = q.colocar(celda); assert not ok and motivo
    print('rechazo con motivo: "%s"' % motivo)
    # deseleccionar y celdas rojas ocultas
    q.cambiar_nivel('2x2x2'); pid = sorted(q.piezas)[0]; q.seleccionar(pid); assert q.sel == pid
    q.deseleccionar(); assert q.sel is None and q.fantasmas() == []
    q.seleccionar(pid); todas = q.fantasmas(True); verdes = q.fantasmas(False)
    assert all(ok for _, ok in verdes) and len(verdes) <= len(todas)
    print('deseleccionar y filtro de celdas rojas: OK')
    q.poner_ocultar_sobrantes(False); tipos = [q.piezas[x].tipo for x in q.visibles()]
    assert tipos == ['esquina'] * 8 + ['arista'] * 12 + ['cara'] * 6 + ['centro'], tipos
    print('orden de la bandeja (esquinas, aristas, caras, centro): OK')
    # modo solucion: cubos separados una celda, uno por cada cubo de la figura
    for n in ORDEN:
        p.cambiar_nivel(n); dims, lista = p.solucion_nivel()
        assert len(lista) == p.n_cubos(n) and len({c for _, c, _ in lista}) == len(lista)
        pos = [tuple(2 * c[i] - (dims[i] - 1) for i in range(3)) for _, c, _ in lista]
        assert all(sum(abs(a[i] - b[i]) for i in range(3)) >= 2 for a in pos for b in pos if a != b)
    print('solucion para mostrar (separada una celda): OK')
    print('TODO OK')
main()
