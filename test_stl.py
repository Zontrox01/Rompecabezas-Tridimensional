"""Pruebas de los archivos STL (sin pantalla): python test_stl.py"""
import math, os, struct, tempfile
from modelo import *
import generar_stl as g

def leer_stl(ruta):
    with open(ruta, 'rb') as f:
        f.read(80); n = struct.unpack('<I', f.read(4))[0]; tris = []
        for _ in range(n):
            d = struct.unpack('<12fH', f.read(50)); tris.append((d[3:6], d[6:9], d[9:12]))
    return tris

def prueba_medidas():
    m = g.Medidas()
    assert m.comprobar() == [], m.comprobar()
    assert g.Medidas(lado=20).comprobar(), 'un cubo de 20 mm con estos tetones debe dar aviso'
    print('medidas por defecto sin avisos; aviso con un lado demasiado pequeno: OK')

def prueba_piezas(piezas):
    m = g.Medidas()
    for pid, pz in piezas.items():
        mesh = g.construir(pz, m)
        assert mesh.cerrada(), pz.nombre
        assert abs(mesh.volumen() - g.volumen_esperado(pz, m)) < 1e-3 * m.lado ** 3, pz.nombre
        # ningun tetón ni agujero de la pieza se corta con otro (se muestrean puntos de cada cilindro, con 0,3 mm de margen)
        cils = []
        for f in g.caracteristicas(pz, m):
            n = f['normal']; u, v = g.EJES_CARA[n]
            for cu, cv in f['centros']:
                p0 = tuple(m.lado / 2 * n[i] + cu * u[i] + cv * v[i] for i in range(3))
                za, zb = (0.0, m.lt) if f['tipo'] == 'P' else (-m.ph, 0.0)
                cils.append((p0, n, u, v, m.rt if f['tipo'] == 'P' else m.rh, za, zb))
        def dentro(p, c, margen):
            p0, n, u, v, r, za, zb = c; d = tuple(p[i] - p0[i] for i in range(3))
            z = g.dot(d, n); x, y = g.dot(d, u), g.dot(d, v)
            return za - margen <= z <= zb + margen and x * x + y * y <= (r + margen) ** 2
        for i in range(len(cils)):
            p0, n, u, v, r, za, zb = cils[i]
            for j in range(len(cils)):
                if i == j: continue
                for kz in range(6):
                    z = za + (zb - za) * kz / 5
                    for kr in range(4):
                        for ka in range(12):
                            rr = r * kr / 3.0; a = 2 * math.pi * ka / 12
                            p = tuple(p0[q] + z * n[q] + rr * math.cos(a) * u[q] + rr * math.sin(a) * v[q] for q in range(3))
                            assert not dentro(p, cils[j], 0.3), (pz.nombre, i, j)
        R, cara, pen = g.mejor_orientacion(pz)
        assert pen < 100, pz.nombre + ' necesita soportes'
    print('27 mallas cerradas, volumen correcto, sin tetones ni agujeros que se toquen, ninguna necesita soportes: OK')

def prueba_archivos(piezas):
    with tempfile.TemporaryDirectory() as d:
        g.main(['--salida', d])
        nombres = sorted(os.listdir(d)); assert len(nombres) == 29, len(nombres)
        for pid, pz in piezas.items():
            ruta = os.path.join(d, pz.nombre.replace('.', '_') + '.stl'); tris = leer_stl(ruta)
            zs = [v[2] for t in tris for v in t]
            assert abs(min(zs)) < 1e-4, 'debe apoyar en la cama (z=0)'
            xs = [v[0] for t in tris for v in t]; ys = [v[1] for t in tris for v in t]
            assert max(zs) - min(zs) >= 30 and max(xs) - min(xs) >= 30 and max(ys) - min(ys) >= 30
            assert max(zs) - min(zs) < 30 + 2 * 3.1 and max(xs) - min(xs) < 30 + 2 * 3.1, pz.nombre
        print('27 archivos STL + 2 bloques de prueba: se leen bien, apoyan en la cama y miden lo esperado: OK')

def prueba_encajes(piezas, datos):
    """Con las medidas reales: en la solucion de cada nivel, cada tetón de una pieza queda justo en el eje de un agujero de la vecina."""
    m = g.Medidas(); h = m.lado / 2
    for nivel, niv in datos['niveles'].items():
        col = {}
        for pid, c, ri in niv['solucion']:
            R = ROTS[ri]; feats = []
            for f in g.caracteristicas(piezas[pid], m):
                n = f['normal']; u, v = g.EJES_CARA[n]
                for cu, cv in f['centros']:
                    p0 = tuple(h * n[i] + cu * u[i] + cv * v[i] for i in range(3))
                    pw = aplicar(R, p0); pw = tuple(pw[i] + m.lado * c[i] for i in range(3))
                    feats.append((aplicar(R, n), f['tipo'], pw))
            col[tuple(c)] = feats
        celdas = set(col); pares = 0
        for c, feats in col.items():
            for d in DIRS:
                v = vecino(c, d); mios = [f for f in feats if f[0] == d]
                if v in celdas:
                    suyos = [f for f in col[v] if f[0] == (-d[0], -d[1], -d[2])]
                    assert len(mios) == len(suyos) == 2, (nivel, c, d)
                    for f in mios:
                        assert any(s[1] != f[1] and max(abs(s[2][i] - f[2][i]) for i in range(3)) < 1e-6 for s in suyos), (nivel, c, d)
                    pares += 1
                else:
                    assert not mios, (nivel, c, d, 'cara exterior con tetones o agujeros')
        print('nivel', nivel, ': %d uniones, cada tetón coincide con el eje de un agujero: OK' % pares)

if __name__ == '__main__':
    piezas, datos = cargar()
    prueba_medidas(); prueba_piezas(piezas); prueba_archivos(piezas); prueba_encajes(piezas, datos)
    print('TODO OK')
