"""Pruebas de la logica del disenador de piezas STL (sin Qt): python test_diseno.py"""
import json, os, random, struct, tempfile, xml.etree.ElementTree as ET
import diseno as D, generar_stl as g, planos
from flechas import nueva_orientacion
from partida import Partida
from modelo import ROTS

def prueba_pieza_y_defecto():
    d = D.Diseno()
    assert d.pieza.nombre == '21.Cara.01'
    assert d.errores() == [] and d.avisos() == [] and d.valores['desplazamiento'] == 7.5 and not d.alambre
    der = d.derivados()
    assert abs(der['radio_agujero'] - 2.9) < 1e-9 and abs(der['profundidad_agujero'] - 3.4) < 1e-9 and abs(der['pared_agujeros'] - 1.2) < 1e-9
    assert 26000 < der['volumen'] < 28000
    print('diseno sobre 21.Cara.01, medidas por defecto sin errores ni avisos, derivados correctos: OK')

def prueba_cambios_y_cache():
    d = D.Diseno(); m0 = d.malla_vista(); assert d.malla_vista() is m0           # se reutiliza mientras no cambien las medidas
    d.poner('lado', 36.0)
    assert d.valores['desplazamiento'] == 9.0                                      # la separacion automatica sigue al lado
    m1 = d.malla_vista(); assert m1 is not m0
    d.poner('desplazamiento_auto', False); d.poner('desplazamiento', 8.0); d.poner('lado', 40.0)
    assert d.valores['desplazamiento'] == 8.0 and d.medidas().desp == 8.0
    d.poner('holgura', 0.3); assert abs(d.medidas().rh - 3.0) < 1e-9
    d.defecto(); assert d.valores == D.DEFECTO and d.malla_vista() is not m1
    print('cambiar medidas: separacion automatica, cache de la malla y valores por defecto: OK')

def prueba_errores_y_avisos():
    d = D.Diseno()
    d.poner('desplazamiento_auto', False); d.poner('desplazamiento', 13.0); e = d.errores()
    assert e and 'se salen de la cara' in e[0] and d.malla_vista() is None
    d.defecto(); d.poner('desplazamiento_auto', False); d.poner('desplazamiento', 2.1)
    assert any('se tocan' in x for x in d.errores())
    d.defecto(); d.poner('largo_teton', 6.0); assert any('se cortan' in x for x in d.errores())
    d.defecto(); d.poner('largo_teton', 7.9); d.poner('prof_extra', 2.0); assert d.errores()
    d.defecto(); d.poner('radio_teton', 3.5); assert d.errores() or d.avisos()
    d.defecto(); d.poner('holgura', 0.9); assert d.errores() == [] and any('holgura' in a.lower() for a in d.avisos())
    d.defecto(); d.poner('largo_teton', 1.5); assert any('agarran poco' in a for a in d.avisos())
    d.defecto(); d.poner('lado', 20.0); assert d.errores() or d.avisos()
    print('errores (impiden generar) y avisos (solo advierten) segun las medidas: OK')

def prueba_malla_vista():
    d = D.Diseno(); mv = d.malla_vista()
    xs = [c for t in mv['tris'] for v in t for c in v]
    saliente = d.medidas().lt / d.medidas().lado
    assert -0.5 - saliente - 1e-3 <= min(xs) < -0.5 and 0.5 < max(xs) <= 0.5 + saliente + 1e-3       # el cubo es de lado 1; los tetones sobresalen
    assert set(mv['clases']) == {0, 1, 2} and set(k for _, _, k in mv['aristas']) == {0, 1, 2}
    assert all(abs(sum(c * c for c in n) - 1) < 1e-6 for n in mv['normales'])
    assert len(mv['tris']) == len(mv['normales']) == len(mv['clases'])
    assert len(mv['aristas']) > 100
    print('malla para la vista 3D: cubo unidad, tetones fuera, agujeros dentro, aristas visibles: OK')

def prueba_robustez():
    d = D.Diseno(); rnd = random.Random(3); probadas = 0
    for _ in range(80):
        m = g.Medidas(rnd.uniform(20, 60), rnd.uniform(1, 6), rnd.uniform(1, 8), rnd.uniform(0, 1), rnd.uniform(0.1, 2), rnd.choice(range(12, 65, 4)),
                      None if rnd.random() < 0.5 else rnd.uniform(2, 25))
        if m.errores(): continue
        mesh = g.construir(d.pieza, m)
        assert mesh.cerrada() and abs(mesh.volumen() - g.volumen_esperado(d.pieza, m)) < 1e-3 * m.lado ** 3
        probadas += 1
    assert probadas > 20
    print('%d combinaciones de medidas validas al azar: mallas cerradas y de volumen correcto: OK' % probadas)

def prueba_configuracion():
    d = D.Diseno(); d.poner('lado', 34.0); d.poner('holgura', 0.25); d.poner('desplazamiento_auto', False); d.poner('desplazamiento', 8.5); d.alambre = True
    with tempfile.TemporaryDirectory() as t:
        ruta = os.path.join(t, 'sub', 'mi_config.json'); d.guardar(ruta)
        e = D.Diseno(); e.cargar(ruta)
        assert e.valores == d.valores and e.alambre is True and e.medidas().a_dict() == d.medidas().a_dict()
        for contenido in ('no es json', '{"a": 1}', json.dumps({'tipo': 'diseno_stl', 'medidas': {'lado': 'abc'}}), '[]'):
            malo = os.path.join(t, 'malo.json'); open(malo, 'w').write(contenido)
            f = D.Diseno(); antes = dict(f.valores)
            try: f.cargar(malo); raise AssertionError('debia fallar: ' + contenido)
            except ValueError as ex: assert str(ex)
            assert f.valores == antes
        parcial = os.path.join(t, 'parcial.json'); open(parcial, 'w').write(json.dumps({'tipo': 'diseno_stl', 'medidas': {'lado': 33.0}}))
        p = D.Diseno(); p.cargar(parcial); assert p.valores['lado'] == 33.0 and p.valores['holgura'] == D.DEFECTO['holgura']
    print('guardar y cargar configuracion: ida y vuelta, archivos no validos y configuraciones parciales: OK')

def prueba_generar():
    d = D.Diseno(); d.poner('holgura', 0.3)
    progreso = []
    with tempfile.TemporaryDirectory() as t:
        destino = os.path.join(t, 'nueva', 'carpeta')
        rutas = d.generar(destino, lambda k, n, nombre: progreso.append((k, n, nombre)))
        nombres = sorted(os.listdir(destino))
        assert len(rutas) == len(nombres) == 29 and nombres[0] == '01_Esquina_01.stl' and '27_Centro_01.stl' in nombres and 'prueba_ajuste_agujeros.stl' in nombres
        assert [p[0] for p in progreso] == list(range(1, 30)) and all(p[1] == 29 for p in progreso)
        with open(os.path.join(destino, '21_Cara_01.stl'), 'rb') as f:
            f.read(80); n = struct.unpack('<I', f.read(4))[0]; assert n > 1000 and os.path.getsize(f.name) == 84 + 50 * n
        otro = D.Diseno(); r2 = otro.generar(os.path.join(t, 'b'))
        assert open(rutas[0], 'rb').read() != open(r2[0], 'rb').read()
        d.poner('lado', 20.0); d.poner('desplazamiento_auto', False); d.poner('desplazamiento', 13.0)
        try: d.generar(os.path.join(t, 'c')); raise AssertionError('debia fallar')
        except ValueError: assert not os.path.exists(os.path.join(t, 'c'))
    print('generar archivos STL en la carpeta elegida: 29 archivos, con avance, y sin generar nada si hay errores: OK')

def prueba_planos():
    d = D.Diseno(); p = d.planta()
    assert sum(1 for q in p if q[0] == 'r') == 6
    textos = [q[3] for q in p if q[0] == 't']
    for cara in ('Arriba', 'Abajo', 'Izquierda', 'Derecha', 'Delante', 'Detrás'): assert cara in textos
    assert textos.count('lisa') == 1 and sum(1 for t in textos if t.startswith('2 tetones')) == 3 and sum(1 for t in textos if t.startswith('2 agujeros')) == 2
    assert sum(1 for q in p if q[0] == 'c') == 10
    det = d.detalle(); tx = ' '.join(q[3] for q in det if q[0] == 't')
    for frag in ('tetón Ø 5.4', 'agujero Ø 5.8', 'largo del tetón 3', 'profundidad del agujero 3.4', 'holgura 0.2', 'extra 0.4'): assert frag in tx, frag
    d.poner('radio_teton', 2.5); d.poner('holgura', 0.3); tx = ' '.join(q[3] for q in d.detalle() if q[0] == 't')
    assert 'tetón Ø 5' in tx and 'agujero Ø 5.6' in tx and 'holgura 0.3' in tx
    for dib, w, h in ((d.planta(), 1000, 640), (d.detalle(), 700, 520)):
        ET.fromstring(planos.a_svg(dib, w, h))
        esc, ox, oy = planos.ajuste(dib, w, h)
        x0, y0, x1, y1 = planos.caja(dib, esc)
        assert ox + x0 * esc >= 13 and oy + y0 * esc >= 13 and ox + x1 * esc <= w - 13 and oy + y1 * esc <= h - 13
    print('planos: seis caras en planta con sus tetones y agujeros, detalle con cotas que siguen a las medidas y encajan en el marco: OK')

def prueba_orientacion():
    p = Partida(); p.seleccionar(sorted(p.piezas)[0])
    for obj in (('flecha', 0, 1), ('flecha', 2, -1), ('vertice', (1, 1, 1)), ('vertice', (-1, 1, -1))):
        p.ori = 0; ori = nueva_orientacion(p.ori, obj)
        if obj[0] == 'flecha': p.rotar(obj[1], obj[2])
        else: p.rotar_vertice(obj[1])
        assert ori == p.ori, obj
    assert nueva_orientacion(5, None) == 5
    print('giro de la pieza del disenador igual que en el juego (caras y vertices): OK')

if __name__ == '__main__':
    prueba_pieza_y_defecto(); prueba_cambios_y_cache(); prueba_errores_y_avisos(); prueba_malla_vista(); prueba_robustez()
    prueba_configuracion(); prueba_generar(); prueba_planos(); prueba_orientacion(); print('TODO OK')
