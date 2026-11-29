"""Pruebas de los numeros serigrafiados: python test_numeros.py"""
from numeros import *

def giro180(rects):
    return {(round(-x1, 6), round(-y1, 6), round(-x0, 6), round(-y0, 6)) for x0, y0, x1, y1 in rects}

def principal(rects):
    return {tuple(round(v, 6) for v in r) for r in rects}

for n in range(1, 28):
    t = '%02d' % n
    con = rectangulos(t); sin = rectangulos(t, subrayado=False)
    sub = con[-1]
    # el subrayado queda debajo de los digitos, no los toca y cabe en la cara
    assert sub[3] < min(r[1] for r in sin) - 0.02, t
    assert sub[0] < min(r[0] for r in sin) and sub[2] > max(r[2] for r in sin)
    # no invade la zona de los tetones/agujeros (diagonal a 0.25 con radio 0.1 -> desde 0.15)
    assert all(abs(v) < 0.15 for r in con for v in (r[0], r[2])) and all(abs(v) < 0.15 for r in con for v in (r[1], r[3])), t
    # girado 180 grados, el numero no coincide con el original: se distingue al derecho y al reves
    assert giro180(con) != principal(con), t
# sin subrayado, 06 y 90 serian indistinguibles al girarlos; con subrayado no
assert giro180(rectangulos('06', False)) == principal(rectangulos('90', False))
assert giro180(rectangulos('06')) != principal(rectangulos('90'))
print('numeros con subrayado: se distingue al derecho y al reves en 01-27: OK')
