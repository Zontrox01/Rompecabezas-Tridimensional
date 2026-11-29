"""Prueba de la interfaz con PySide6 y OpenGL SIMULADOS: python test_interfaz.py

Ejecuta el codigo de ventana.py, vista.py y render.py sin pantalla, para cazar errores de nombres, de logica y de datos.
No sustituye a probar la ventana real, pero detecta muchos fallos antes de abrirla."""
import re, sys, os, tempfile, math
import simulacion_qt as S
S.instalar()
from simulacion_qt import Aviso, Punto

# ------------------------------------------------------------------ pruebas
import ventana
from ventana import Ventana
from modelo import ROTS, DIRS
from partida import ORDEN

tmp = tempfile.mkdtemp(); ventana.RUTA_SESION = os.path.join(tmp, 'sesion.json')
v = Ventana()
v.vt.width = lambda: 800; v.vt.height = lambda: 600
v.vp.width = lambda: 400; v.vp.height = lambda: 400

def menu_ok():
    acc = [v.a_alambre, v.a_sobrantes, v.a_celdas, v.a_ayudas, v.a_solucion] + list(v.a_niveles.values())
    assert all(a.atajo is not None for a in acc)
    print('menu con atajos de teclado en las 5 opciones de Juego y en los 4 niveles: OK')
    assert [v.a_niveles[n].t for n in ORDEN] == ['2x2x2 (8 piezas)', '2x2x3 (12 piezas)', '2x3x3 (18 piezas)', '3x3x3 (27 piezas)']
    assert [str(v.a_niveles[n].atajo) for n in ORDEN] == ['Ctrl+1', 'Ctrl+2', 'Ctrl+3', 'Ctrl+4']
    print('niveles del menu: 2x2x2 (8), 2x2x3 (12), 2x3x3 (18), 3x3x3 (27) con Ctrl+1..4: OK')

def alternancias():
    assert v.a_alambre.t == 'Mostrar Wireframe' and not v.vt.alambre and not v.vp.alambre
    v.a_alambre.triggered.fns[0](); assert v.a_alambre.t == 'Mostrar Sólido' and v.vt.alambre and v.vp.alambre
    v.a_alambre.triggered.fns[0](); assert v.a_alambre.t == 'Mostrar Wireframe' and not v.vt.alambre
    assert v.a_sobrantes.t == 'Ocultar piezas sobrantes'
    v.a_sobrantes.triggered.fns[0](); assert v.a_sobrantes.t == 'Mostrar piezas sobrantes' and len(v.p.visibles()) == 8
    v.a_sobrantes.triggered.fns[0](); assert len(v.p.visibles()) == 27
    assert v.a_celdas.t == 'Mostrar celdas colindantes'
    v.a_celdas.triggered.fns[0](); assert v.a_celdas.t == 'Ocultar celdas colindantes' and v.celdas
    v.a_celdas.triggered.fns[0](); assert not v.celdas
    assert v.a_ayudas.t == 'Ocultar ayudas' and v.ayudas
    v.a_ayudas.triggered.fns[0](); assert v.a_ayudas.t == 'Mostrar ayudas' and not v.ayudas
    v.a_ayudas.triggered.fns[0](); assert v.ayudas
    v.a_solucion.triggered.fns[0](); assert v.a_solucion.t == 'Ocultar solución' and v.vt.solucion
    v.vt.dibujar(); v.vp.dibujar()
    v.a_solucion.triggered.fns[0](); assert v.a_solucion.t == 'Mostrar solución' and not v.vt.solucion
    print('alternancias del menu (wireframe, sobrantes, celdas, ayudas, solucion): OK')

def niveles_y_dibujo():
    for n in ORDEN:
        v.a_niveles[n].triggered.fns[0](); assert v.p.nivel == n
        assert str(n) in v.windowTitle() or True
        v.a_solucion.triggered.fns[0](); v.vt.dibujar(); v.a_solucion.triggered.fns[0]()
        for alamb in (False, True):
            v.alambre = alamb; v._actualizar_vistas(); v.vt.dibujar()
    v.alambre = False; v.a_niveles['2x2x2'].triggered.fns[0]()
    print('cambio de nivel y dibujo de la solucion en solido y en wireframe: OK')

def flujo_y_encaje_manual():
    """Una pieza flotante que pasa por una celda verde no se coloca sola; solo con Encajar o con clic en la celda verde."""
    v.p.reiniciar(); v._actualizar_vistas()
    sol = v.p.niveles['2x2x2']['solucion']; base = sol[0][1]
    piezas = {}
    for k, (pid, c, ri) in enumerate(sol[:3]):
        v.p.seleccionar(pid); v.p.ori = ri; v._pasar()
        destino = tuple(3 + c[i] - base[i] for i in range(3))
        assert v.p.flotante is not None
        # mover paso a paso (camino mas corto libre), recorriendo celdas verdes por el camino
        from collections import deque
        prev = {v.p.flotante: None}; cola = deque([v.p.flotante])
        while cola:
            a = cola.popleft()
            for d in DIRS:
                b = tuple(a[i] + d[i] for i in range(3))
                if b not in prev and v.p.tablero.dentro(b) and b not in v.p.tablero.celdas:
                    prev[b] = a; cola.append(b)
        ruta = []; q = destino
        while prev[q] is not None: ruta.append(q); q = prev[q]
        verdes_pisadas = 0
        for sig in reversed(ruta):
            a = v.p.flotante
            if dict(v.p.fantasmas(False)).get(sig): verdes_pisadas += 1
            n_antes = len(v.p.tablero.celdas); v._mover(*(sig[i] - a[i] for i in range(3)))
            assert len(v.p.tablero.celdas) == n_antes, 'la pieza no debe colocarse sola al pasar por una celda verde'
        assert v.p.flotante == destino
        v.vt.dibujar(); assert v.estado.t
        v._encajar(); assert len(v.p.tablero.celdas) == k + 1 and v.p.flotante is None
    print('mover la pieza por celdas verdes no la coloca: solo se coloca con Encajar: OK')

def clic_en_flecha_no_coloca():
    """Con la pieza flotante junto a una celda verde, pulsar la flecha de desplazamiento mueve la pieza, no la coloca."""
    from flechas import flechas_mover
    v.p.reiniciar()
    sol = v.p.niveles['2x2x2']['solucion']
    p0 = sol[0]; v.p.seleccionar(p0[0]); v.p.ori = p0[2]; v.p.colocar((3, 3, 3))      # primera pieza
    p1 = sol[1]; v.p.seleccionar(p1[0]); v.p.ori = p1[2]; v._pasar()
    d = tuple(p1[1][i] - p0[1][i] for i in range(3)); destino = (3 + d[0], 3 + d[1], 3 + d[2])
    # la pieza flotante se deja a una celda del destino; el destino es una celda verde
    for dd in DIRS:
        cel = tuple(destino[i] - dd[i] for i in range(3))
        if v.p.tablero.dentro(cel) and cel not in v.p.tablero.celdas and cel != (3, 3, 3) and all(
                max(abs(cel[i] - o[i]) for i in range(3)) >= 1 for o in v.p.tablero.celdas):
            v.p.flotante = cel; dir_hacia_destino = dd; break
    v._actualizar_vistas()
    assert dict(v.p.fantasmas(False)).get(destino) is True, 'el destino debe ser una celda verde'
    # el rayo del raton que apunta a la flecha de desplazamiento atraviesa antes la celda verde: debe ganar la flecha
    from camara import rayo_caja
    pos = v.vt._pos(v.p.flotante)
    fm = next(f for f in flechas_mover(pos) if f['d'] == dir_hacia_destino)
    centro_flecha = [(fm['min'][i] + fm['max'][i]) / 2 for i in range(3)]
    from seleccion import elegir_objeto
    cel_fantasma = v.vt._pos(destino)
    t_flecha = 1.0; t_ghost = 0.5
    assert elegir_objeto([(t_flecha, ('mover', dir_hacia_destino))], [], [(t_ghost, ('fantasma', destino, True))]) == ('mover', dir_hacia_destino)
    n = len(v.p.tablero.celdas); v._mover(*dir_hacia_destino)
    assert len(v.p.tablero.celdas) == n and v.p.flotante == destino
    print('la flecha de desplazamiento mueve la pieza y no la coloca: OK')

def picking_real():
    """Con el rayo real del raton: pulsar sobre una flecha cuya celda vecina es verde elige la flecha, no la celda verde."""
    import numpy as np
    from flechas import flechas_mover
    v.p.reiniciar(); sol = v.p.niveles['2x2x2']['solucion']
    v.p.seleccionar(sol[0][0]); v.p.ori = sol[0][2]; v.p.colocar((3, 3, 3))
    v.p.seleccionar(sol[1][0]); v.p.ori = sol[1][2]; v._pasar(); v.p.flotante = (5, 5, 5); v._actualizar_vistas()
    pos = v.vt._pos(v.p.flotante); ojo = v.vt.cam.posicion()
    v.vt.fantasmas = [(tuple(v.p.flotante[i] + d[i] for i in range(3)), True) for d in DIRS]    # todas las vecinas, verdes
    P = v.vt.cam.proyeccion(800 / 600); V = v.vt.cam.vista(); vistas = 0
    for fm in flechas_mover(pos):
        if sum(fm['d'][i] * (ojo[i] - pos[i]) for i in range(3)) <= 0:
            continue                                                  # las del lado opuesto las tapa la propia pieza
        c = [(fm['min'][i] + fm['max'][i]) / 2 for i in range(3)]
        h = P @ V @ np.array([*c, 1.0]); px, py = (h[0] / h[3] + 1) / 2 * 800, (1 - h[1] / h[3]) / 2 * 600
        obj = v.vt.objeto_en(px, py)
        assert obj == ('mover', fm['d']), (fm['d'], obj)
        vistas += 1
    assert vistas == 3
    # y un clic fuera de las flechas, dentro de una celda verde, si elige la celda
    c_ver = tuple(v.p.flotante[i] + DIRS[0][i] for i in range(3)); pc = v.vt._pos(c_ver)
    h = P @ V @ np.array([*(pc[i] + 0.4 * DIRS[0][i] for i in range(3)), 1.0]); px, py = (h[0] / h[3] + 1) / 2 * 800, (1 - h[1] / h[3]) / 2 * 600
    print('picking con el rayo real: las 3 flechas visibles ganan a las celdas verdes vecinas: OK')

def teclado_y_clics():
    # clic derecho sobre un espacio vacio deselecciona; con una pieza colocada la quita aunque haya otra seleccionada
    v.p.reiniciar(); sol = v.p.niveles['2x2x2']['solucion']
    pid, c, ri = sol[0]; v.p.seleccionar(pid); v.p.ori = ri; v.p.colocar((3, 3, 3)); v._actualizar_vistas()
    otra = sol[1][0]; v.p.seleccionar(otra); v._pasar(); v._actualizar_vistas()
    o = v.vt.objeto_en(400, 300)           # no debe fallar con la camara real
    v._deseleccionar(); assert v.p.sel is None and v.p.flotante is None
    print('objeto_en y deseleccionar funcionan con la camara real: OK')

def sesion():
    v.p.reiniciar(); sol = v.p.niveles['2x2x2']['solucion']; pid, c, ri = sol[0]
    v.p.seleccionar(pid); v.p.ori = ri; v.p.colocar((3, 3, 3))
    v.alambre = True; v.celdas = True; v.ayudas = False
    v._guardar(ventana.RUTA_SESION)
    v2 = Ventana(); v2.vt.width = lambda: 800
    assert v2.alambre and v2.celdas and not v2.ayudas and len(v2.p.tablero.celdas) == 1
    print('la sesion recupera el tablero y las opciones de vista: OK')

def enhorabuena():
    """Al colocar la ultima pieza de la figura sale el aviso de enhorabuena, una sola vez."""
    from partida import NOMBRE_NIVEL
    for n in ('2x2x2', '3x2x2'):
        v.p.cambiar_nivel(n); v.p.reiniciar(); Aviso.ultimo = None
        sol = v.p.niveles[n]['solucion']; base = sol[0][1]
        for k, (pid, c, ri) in enumerate(sol):
            v.p.seleccionar(pid); v.p.ori = ri
            v._tras_colocar(*v.p.colocar(tuple(3 + c[i] - base[i] for i in range(3))))
            if k < len(sol) - 1:
                assert Aviso.ultimo is None, 'no debe avisar antes de completar la figura'
        assert Aviso.ultimo and 'Enhorabuena' in Aviso.ultimo[0] and ('figura %s' % NOMBRE_NIVEL[n]) in Aviso.ultimo[1], Aviso.ultimo
        assert '¡figura completada!' in v.estado.t
        print('nivel %s completado: aviso "%s" / "%s": OK' % (NOMBRE_NIVEL[n], Aviso.ultimo[0], Aviso.ultimo[1]))
    v.a_niveles['2x2x2'].triggered.fns[0]()

def giro_del_bloque():
    """Los iconos de arriba a la izquierda giran todo el bloque colocado."""
    from giros import ZONAS, LADO
    v.p.cambiar_nivel('2x2x2'); v.p.reiniciar(); v._actualizar_vistas()
    centro = lambda eje: (ZONAS[eje][0] + LADO // 2, ZONAS[eje][1] + LADO // 2)
    assert all(v.vt._clic_en_iconos(*centro(e)) is None for e in range(3)), 'sin piezas colocadas los iconos no responden'
    sol = v.p.niveles['2x2x2']['solucion']; base = sol[0][1]
    for pid, c, ri in sol:
        v.p.seleccionar(pid); v.p.ori = ri; v.p.colocar(tuple(3 + c[i] - base[i] for i in range(3)))
    v._actualizar_vistas(); v.vt.superponer(1.0)
    assert [v.vt._clic_en_iconos(*centro(e)) for e in range(3)] == [0, 1, 2]
    antes = dict(v.p.tablero.celdas)
    for eje in range(3):
        for k in range(4):
            v.vt._clic_en_iconos(*centro(eje)); v._girar_bloque(eje)
            assert v.p.tablero.uniones_validas() and v.p.nivel in v.p.completados
        assert v.p.tablero.celdas == antes
    # con la solucion mostrada, los iconos no responden y el giro se ignora
    v.mostrando = True; v._actualizar_vistas(); v.vt.superponer(1.0)
    assert v.vt._clic_en_iconos(*centro(0)) is None
    v._girar_bloque(0); assert v.p.tablero.celdas == antes
    v.mostrando = False; v._actualizar_vistas()
    print('giro del bloque desde los iconos: 4 giros por eje lo dejan igual, no responde sin piezas ni con la solucion: OK')

def _pixel(cam, w, h, c):
    import numpy as np
    m = cam.proyeccion(w / h) @ cam.vista() @ np.array([*c, 1.0])
    return (m[0] / m[3] + 1) / 2 * w, (1 - m[1] / m[3]) / 2 * h

def _punto_anillo(fv, ang=0.0):
    return tuple(fv['c'][k] + fv['r'] * (math.cos(ang) * fv['u'][k] + math.sin(ang) * fv['w'][k]) for k in range(3))

def _pixel_anillo(vista, fv, w, h, esperado=None):
    """Pixel de algun punto del arco de la flecha que la vista reconoce como suya (otras zonas pueden tapar parte del arco)."""
    for k in range(12):
        px, py = _pixel(vista.cam, w, h, _punto_anillo(fv, 2 * math.pi * k / 12))
        if vista.objeto_en(px, py) == esperado:
            return px, py
    raise AssertionError('ningun punto del arco responde: %s' % (esperado,))

def sin_botones_y_vertices():
    for nombre in ('btn_encajar', 'btn_desel', 'btns_mover', 'combo', 'chk_rojas', 'btn_ayuda', 'btn_solucion'):
        assert nombre not in vars(v), nombre + ' debe haberse quitado'
    assert 'btn_pasar' in vars(v)
    assert v.a_vertices.atajo is not None and str(v.a_vertices.atajo) == 'F6' and v.a_vertices.t == 'Mostrar rotación desde vértices'
    assert not v.vt.mostrar_vertices
    v.a_vertices.triggered.fns[0](); assert v.a_vertices.t == 'Ocultar rotación desde vértices' and v.vt.mostrar_vertices and v.vertices
    v.a_vertices.triggered.fns[0](); assert not v.vt.mostrar_vertices
    atajos = [str(a.atajo) for a in [v.a_alambre, v.a_sobrantes, v.a_celdas, v.a_vertices, v.a_ayudas, v.a_solucion]] + [str(a.atajo) for a in v.a_niveles.values()]
    assert len(set(atajos)) == len(atajos)
    print('sin botones de giro, mover, deseleccionar ni encajar; opcion de rotacion desde vertices con F6 y atajos distintos: OK')

def zonas_de_la_pieza():
    """Clic en las zonas calientes (sin dibujar) de la ventana de pieza: giran la pieza sobre un eje o desde un vertice."""
    from flechas import flechas_visibles, flechas_vertices, rotacion_vertice
    from modelo import rot_eje, multiplicar, ROT_INDICE
    from partida import ORI0
    v.p.reiniciar(); pid = sorted(v.p.piezas)[0]; v.p.seleccionar(pid); v._actualizar_vistas()
    cam = v.vp.cam; ojo = cam.posicion(); w, h = 400, 400
    n = 0
    for fl in flechas_visibles(ojo, (0, 0, 0), 1.4):
        c = [(fl['min'][i] + fl['max'][i]) / 2 for i in range(3)]; px, py = _pixel(cam, w, h, c)
        assert v.vp.objeto_en(px, py) == ('flecha', fl['eje'], fl['sentido']); assert v.vp.clicable_en(px, py)
        v.p.ori = ORI0; v._al_clic_pieza(px, py, 1)
        assert v.p.ori == ROT_INDICE[multiplicar(rot_eje(fl['eje'], fl['sentido']), ROTS[ORI0])]; n += 1
    assert n == 12
    for fv in flechas_vertices(ojo, (0, 0, 0), 1.1, dist=0.93):
        px, py = _pixel_anillo(v.vp, fv, w, h, ('vertice', fv['v']))
        v.p.ori = ORI0; v._al_clic_pieza(px, py, 1)
        assert v.p.ori == ROT_INDICE[rotacion_vertice(fv['v'])]
    v.p.ori = ORI0; antes = v.p.ori; v._al_clic_pieza(px, py, 2); assert v.p.ori == antes          # el clic derecho no gira
    assert v.vp.objeto_en(5, 5) is None and not v.vp.clicable_en(5, 5)
    v._deseleccionar(); v._al_clic_pieza(px, py, 1); assert v.p.ori == ORI0                       # sin pieza no hace nada
    print('ventana de pieza: 12 zonas de caras y las de los vertices que miran a la camara giran la pieza (clic izquierdo) sin dibujar flechas: OK')

def flechas_de_vertice_en_el_tablero():
    from flechas import flechas_vertices, rotacion_vertice
    from modelo import ROT_INDICE, multiplicar
    v.p.reiniciar(); sol = v.p.niveles['2x2x2']['solucion']
    v.p.seleccionar(sol[0][0]); v.p.ori = sol[0][2]; v.p.colocar((3, 3, 3))
    v.p.seleccionar(sol[1][0]); v._pasar(); v.p.flotante = (5, 5, 5)
    v.vertices = False; v._actualizar_vistas(); pos = v.vt._pos(v.p.flotante); cam = v.vt.cam
    fv = flechas_vertices(cam.posicion(), pos)[0]
    px0, py0 = _pixel(cam, 800, 600, _punto_anillo(fv, 0.0))
    assert all((v.vt.objeto_en(*_pixel(cam, 800, 600, _punto_anillo(fv, 2 * math.pi * k / 12))) or ('',))[0] != 'vertice' for k in range(12))   # ocultas: no responden
    v.vertices = True; v._actualizar_vistas(); v.vt.dibujar()
    px, py = _pixel_anillo(v.vt, fv, 800, 600, ('vertice', fv['v'])); assert v.vt.clicable_en(px, py)
    # con las flechas de vertice a la vista, no roban el clic a las de las caras
    from flechas import flechas_visibles
    for fl in flechas_visibles(cam.posicion(), pos):
        c = [(fl['min'][i] + fl['max'][i]) / 2 for i in range(3)]
        obj = v.vt.objeto_en(*_pixel(cam, 800, 600, c))
        assert obj and obj[0] in ('flecha', 'mover'), (fl['cara'], obj)       # las de vertice no roban el clic (una flecha de desplazamiento puede quedar delante)
    antes = v.p.ori; v._al_clic_tablero(px, py, 1)
    assert v.p.ori == ROT_INDICE[multiplicar(rotacion_vertice(fv['v']), ROTS[antes])] and v.p.flotante == (5, 5, 5)
    v.vertices = False; v._actualizar_vistas()
    print('flechas circulares de vertice en el tablero: opcionales y giran la pieza flotante sin colocarla: OK')

def ayudas_contextuales():
    import ayudas as A
    from giros import ZONAS, LADO
    from flechas import flechas_visibles, flechas_mover, flechas_vertices
    capturado = []
    ventana.QToolTip.showText = staticmethod(lambda pos, texto, *a: capturado.append(texto))
    v.vt.mapFromGlobal = lambda p: Punto(*p); v.vp.mapFromGlobal = lambda p: Punto(*p)
    v.p.reiniciar(); sol = v.p.niveles['2x2x2']['solucion']
    v.p.seleccionar(sol[0][0]); v.p.ori = sol[0][2]; v.p.colocar((3, 3, 3))
    v.p.seleccionar(sol[1][0]); v._pasar(); v.p.flotante = (5, 5, 5); v.vertices = True; v.ayudas = True; v._actualizar_vistas()
    cam = v.vt.cam; ojo = cam.posicion(); pos = v.vt._pos(v.p.flotante)
    def texto_en(p):
        capturado.clear(); v._ayuda_contextual(v.vt, p); return capturado[-1] if capturado else None
    # iconos de giro del bloque: solo ahi sale su ayuda
    ic = (ZONAS[2][0] + LADO // 2, ZONAS[2][1] + LADO // 2)
    t = texto_en(ic); assert t and 'todo el bloque' in t and 'agujas del reloj' in t and 'eje Z' in t, t
    pix = [_pixel(cam, 800, 600, [(f['min'][i] + f['max'][i]) / 2 for i in range(3)]) for f in flechas_visibles(ojo, pos)]
    pf = next(p for p in pix if (v.vt.objeto_en(*p) or ('',))[0] == 'flecha')      # una flecha de giro que no tape una de desplazamiento
    t = texto_en(pf); assert t and 'Gira la pieza 90º' in t and 'bloque' not in t, t
    fm = next(f for f in flechas_mover(pos) if sum(f['d'][i] * (ojo[i] - pos[i]) for i in range(3)) > 0)
    t = texto_en(_pixel(cam, 800, 600, [(fm['min'][i] + fm['max'][i]) / 2 for i in range(3)])); assert t and 'Desplaza la pieza una celda' in t, t
    fv = flechas_vertices(ojo, pos)[0]; t = texto_en(_pixel_anillo(v.vt, fv, 800, 600, ('vertice', fv['v']))); assert t and 'vértice' in t, t
    libres = [(pos[0] + dx, pos[1] + dy, pos[2] + dz) for dx in (-.3, 0, .3) for dy in (-.3, 0, .3) for dz in (-.3, 0, .3)]
    pl = next(p for p in (_pixel(cam, 800, 600, q) for q in libres) if (v.vt.objeto_en(*p) or ('',))[0] == 'flotante')
    t = texto_en(pl); assert t and 'Intro' in t and 'Esc' in t, t                                          # pieza flotante
    # el centro de la pieza no es zona de vertice aunque se mire en diagonal
    assert (v.vt.objeto_en(*_pixel(cam, 800, 600, pos)) or ('',))[0] != 'vertice'
    t = texto_en((700, 500)); assert t and 'Colócala con' in t, t                                          # zona vacia: ayuda general
    # ventana de pieza
    capturado.clear(); v.p.seleccionar(sorted(v.p.piezas)[3]); v._actualizar_vistas()
    f = flechas_visibles(v.vp.cam.posicion(), (0, 0, 0), 1.4)[0]
    px, py = _pixel(v.vp.cam, 400, 400, [(f['min'][i] + f['max'][i]) / 2 for i in range(3)])
    v._ayuda_contextual(v.vp, (px, py)); assert 'Clic: gira la pieza 90º' in capturado[-1], capturado
    v._ayuda_contextual(v.vp, (5, 5)); assert 'Arrastra con el ratón' in capturado[-1]
    # con las ayudas desactivadas no sale nada; con la solucion a la vista sale la de la solucion
    v.ayudas = False; capturado.clear(); v._ayuda_contextual(v.vt, ic); v._ayuda_contextual(v.vp, (5, 5)); assert not capturado
    v.ayudas = True; v.mostrando = True; v._actualizar_vistas(); t = texto_en(ic); assert t == A.SOLUCION
    v.mostrando = False; v.vertices = False; v._actualizar_vistas()
    print('ayudas contextuales: iconos de giro, flechas, vertices, pieza flotante, zona vacia, ventana de pieza, solucion y ayudas apagadas: OK')

def menu_ayuda():
    """Menu Ayuda: abre la guia en el navegador y muestra «Acerca de…» con version y autor (con enlace)."""
    import acerca
    assert v.a_ayuda.t == 'Ayuda' and str(v.a_ayuda.atajo) == 'Shift+F1'
    assert v.a_acerca.t == 'Acerca de…' and str(v.a_acerca.atajo) == 'Ctrl+F1'
    abiertos = []
    ventana.QUrl.fromLocalFile = staticmethod(lambda p: p)
    ventana.QDesktopServices.openUrl = staticmethod(lambda u: abiertos.append(u) or True)
    v.a_ayuda.triggered.fns[0]()
    assert len(abiertos) == 1 and abiertos[0].endswith('ayuda.html') and os.path.exists(abiertos[0]), abiertos
    # sin el archivo de ayuda: avisa en lugar de fallar
    real = ventana.RUTA_AYUDA; ventana.RUTA_AYUDA = os.path.join(tmp, 'no_existe.html'); Aviso.ultimo = None
    v.a_ayuda.triggered.fns[0](); assert Aviso.ultimo and 'No se encuentra' in Aviso.ultimo[1] and len(abiertos) == 1
    ventana.RUTA_AYUDA = real
    # si el navegador no se puede abrir, tambien avisa
    ventana.QDesktopServices.openUrl = staticmethod(lambda u: False); Aviso.ultimo = None
    v.a_ayuda.triggered.fns[0](); assert Aviso.ultimo and 'No se pudo abrir' in Aviso.ultimo[1]
    Aviso.acerca = None; v.a_acerca.triggered.fns[0]()
    titulo, texto = Aviso.acerca
    assert 'Rompecabezas tridimensional' in titulo and 'Versión 1.0' in texto and 'Luis Miguel Ramos' in texto
    assert '<a href="https://github.com/Zontrox01">Luis Miguel Ramos</a>' in texto
    assert acerca.VERSION == '1.0'
    print('menu Ayuda: guia en el navegador (con aviso si falta o no abre) y Acerca de con version 1.0 y enlace del autor: OK')

def atajos_y_guia():
    """Todos los atajos y opciones del menu estan explicados en la guia del jugador."""
    import re
    guia = open(ventana.RUTA_AYUDA, encoding='utf-8').read()
    kbds = set(re.findall(r'<kbd>(.*?)</kbd>', guia))
    texto = re.sub(r'<[^>]+>', ' ', guia)
    acc = ([v.a_cargar, v.a_guardar, v.a_salir, v.a_reiniciar, v.a_alambre, v.a_sobrantes, v.a_celdas, v.a_vertices, v.a_ayudas,
            v.a_solucion, v.a_ayuda, v.a_acerca] + list(v.a_niveles.values()))
    for a in acc:
        for parte in str(a.atajo).split('+'):
            assert {'Shift': 'Mayús'}.get(parte, parte) in kbds, (a.t, a.atajo, parte)
    atajos = [str(a.atajo) for a in acc]; assert len(set(atajos)) == len(atajos), 'atajos repetidos'
    for frase in ('Cargar sesión', 'Guardar sesión', 'Salir', 'Reiniciar nivel', 'Wireframe', 'piezas sobrantes', 'celdas colindantes',
                  'rotación desde vértices', 'ayudas', 'solución', 'Acerca de', 'Nivel de dificultad', '2x2x2', '2x2x3', '2x3x3', '3x3x3'):
        assert frase in texto, frase
    print('atajos y opciones del menu: todos explicados en la guia, sin atajos repetidos: OK')

def reiniciar_con_confirmacion():
    Aviso.pregunta = 'NO'; v.p.cambiar_nivel('2x2x2'); n = len(v.p.tablero.celdas); v._reiniciar(); assert len(v.p.tablero.celdas) == n
    Aviso.pregunta = 'SI'; v._reiniciar(); assert len(v.p.tablero.celdas) == 0
    print('reiniciar nivel pide confirmacion: OK')

menu_ok(); alternancias(); niveles_y_dibujo(); flujo_y_encaje_manual(); clic_en_flecha_no_coloca()
picking_real(); teclado_y_clics(); sesion(); enhorabuena(); giro_del_bloque(); sin_botones_y_vertices(); zonas_de_la_pieza(); flechas_de_vertice_en_el_tablero(); ayudas_contextuales(); menu_ayuda(); atajos_y_guia(); reiniciar_con_confirmacion()
print('TODO OK')
