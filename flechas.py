"""Flechas de giro sobre las caras de la pieza flotante (geometria pura, comprobable sin pantalla)."""
from modelo import DIRS

EJES = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
COLOR_EJE = [(0.95, 0.30, 0.30), (0.30, 0.85, 0.30), (0.40, 0.55, 1.00)]     # X rojo, Y verde, Z azul

def cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def flechas_cara(n):
    """Flechas de la cara de normal n: una por cada giro de 90 grados cuyo eje no es perpendicular a la cara.
    La flecha apunta hacia donde se mueve esa cara al girar (t = sentido * eje x normal)."""
    out = []
    for ei, a in enumerate(EJES):
        if cruz(a, n) == (0, 0, 0):
            continue
        for s in (1, -1):
            out.append({'cara': n, 'eje': ei, 'sentido': s, 't': tuple(s * c for c in cruz(a, n))})
    return out

def flechas_visibles(ojo, centro, escala=1.0):
    """Flechas de las caras que miran a la camara, con su posicion en el mundo y su caja para el ratón.
    ojo: posicion de la camara; centro: centro de la celda de la pieza (coordenadas del mundo).
    escala > 1 agranda las cajas del raton sin cambiar el dibujo (zonas calientes mas comodas)."""
    res = []
    for n in DIRS:
        cara = [centro[i] + 0.5 * n[i] for i in range(3)]
        if sum(n[i] * (ojo[i] - cara[i]) for i in range(3)) <= 0:
            continue
        for f in flechas_cara(n):
            t = f['t']; w = cruz(n, t)
            # con escala > 1 (zonas calientes sin dibujar) la zona es algo mas ancha, se aleja del centro de la cara para no solaparse
            # con las otras tres y no pasa de 0,46 del centro, para dejar libre la esquina (zona del vertice)
            ctr, med_t, med_w = 0.22 + (escala - 1) * 0.12, 0.17 + (escala - 1) * 0.05, 0.11 * escala
            c = tuple(centro[i] + 0.53 * n[i] + ctr * t[i] for i in range(3))
            ext = [abs(t[i]) * med_t + abs(w[i]) * med_w + abs(n[i]) * 0.04 for i in range(3)]
            f = dict(f); f['w'] = w; f['c'] = c
            f['min'] = [c[i] - ext[i] for i in range(3)]; f['max'] = [c[i] + ext[i] for i in range(3)]
            res.append(f)
    return res

def flechas_mover(centro):
    """Seis flechas de desplazamiento alrededor de la celda de la pieza, una por cada sentido de cada eje,
    colocadas junto a la cara correspondiente y apuntando hacia fuera."""
    res = []
    for ei, a in enumerate(EJES):
        for s in (1, -1):
            d = tuple(s * c for c in a)
            ini = tuple(centro[i] + 0.62 * d[i] for i in range(3))
            fin = tuple(centro[i] + 1.04 * d[i] for i in range(3))
            ext = [abs(d[i]) * 0.21 + (1 - abs(d[i])) * 0.13 for i in range(3)]
            mid = tuple((ini[i] + fin[i]) / 2 for i in range(3))
            res.append({'d': d, 'eje': ei, 'sentido': s, 'ini': ini, 'fin': fin,
                        'min': [mid[i] - ext[i] for i in range(3)], 'max': [mid[i] + ext[i] for i in range(3)]})
    return res


# ---------------------------------------------------------------- rotacion desde los vertices
import math
from modelo import ROT_INDICE

def rotacion_vertice(v):
    """Giro de 120 grados alrededor de la diagonal que pasa por el vertice v = (sx, sy, sz) (signos +-1), en el sentido de las
    agujas del reloj visto desde el vertice hacia el centro. Equivale a dos giros de 90 grados seguidos; para el vertice (+,+,+)
    es X -90 y despues Y -90. Devuelve una matriz de rotacion entera (una de las 24)."""
    n = math.sqrt(3.0); u = tuple(c / n for c in v)
    th = -2 * math.pi / 3                                        # negativo: sentido horario visto desde la punta del eje
    c, s = math.cos(th), math.sin(th)
    K = ((0, -u[2], u[1]), (u[2], 0, -u[0]), (-u[1], u[0], 0))
    R = tuple(tuple(round(c * (i == j) + s * K[i][j] + (1 - c) * u[i] * u[j]) for j in range(3)) for i in range(3))
    assert R in ROT_INDICE, R
    return R

def vertices():
    return [(sx, sy, sz) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]

def flechas_vertices(ojo, centro, escala=1.0, dist=1.12):
    """Flechas circulares de los vertices que miran claramente a la camara. Cada una es un arco de circunferencia centrado en la diagonal del
    vertice, fuera del cubo, con la base (u, w, a) orientada a derechas (u x w = a); se recorre en sentido horario al disminuir el angulo.
    dist: distancia del centro del arco al centro de la pieza (1,12 en el tablero; algo menos en la ventana de pieza, donde no se dibuja)."""
    res = []
    for v in vertices():
        d = [ojo[i] - centro[i] for i in range(3)]
        if sum(v[i] * d[i] for i in range(3)) <= 0.25 * math.sqrt(3.0) * math.sqrt(sum(x * x for x in d)):
            continue                          # solo los vertices que miran claramente a la camara (los del borde de la silueta no se ven bien)
        a = tuple(c / math.sqrt(3.0) for c in v)
        h = (0, 0, 1) if abs(a[2]) < 0.9 else (1, 0, 0)
        u = cruz(a, h); nu = math.sqrt(sum(x * x for x in u)); u = tuple(x / nu for x in u)
        w = cruz(a, u)
        c = tuple(centro[i] + dist * a[i] for i in range(3))
        ext = 0.28 * escala
        res.append({'v': v, 'a': a, 'u': u, 'w': w, 'c': c, 'r': 0.20,
                    'min': [c[i] - ext for i in range(3)], 'max': [c[i] + ext for i in range(3)]})
    return res


def nueva_orientacion(ori, obj):
    """Orientacion (indice 0..23) de una pieza tras pulsar una zona caliente o una flecha:
    obj = ('flecha', eje, sentido) gira 90 grados alrededor de un eje; obj = ('vertice', (sx, sy, sz)) gira desde un vertice."""
    from modelo import ROTS, rot_eje, multiplicar
    if obj and obj[0] == 'flecha':
        R = rot_eje(obj[1], obj[2])
    elif obj and obj[0] == 'vertice':
        R = rotacion_vertice(tuple(obj[1]))
    else:
        return ori
    return ROT_INDICE[multiplicar(R, ROTS[ori])]
