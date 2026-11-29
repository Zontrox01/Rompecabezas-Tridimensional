"""Dibujo OpenGL (funciones fijas, compatible con cualquier tarjeta). Requiere PyOpenGL."""
import math
from OpenGL.GL import *
from camara import a_gl
from modelo import RED, ROTS, CARAS, aplicar

COLORES = {'centro': (0.72, 0.72, 0.76), 'cara': (0.30, 0.55, 0.90),
           'arista': (0.30, 0.78, 0.45), 'esquina': (0.95, 0.60, 0.25)}
MITAD = 0.47
_CARAS = [((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]),
          ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
          ((0, 1, 0), [(-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)]),
          ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
          ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
          ((0, 0, -1), [(-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)])]

def iniciar():
    glClearColor(0.12, 0.13, 0.16, 1.0)
    glEnable(GL_DEPTH_TEST); glEnable(GL_NORMALIZE)
    glEnable(GL_LIGHTING); glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL); glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.9, 0.9, 0.9, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.38, 0.38, 0.42, 1.0))
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

def preparar_camara(cam, ancho, alto):
    glMatrixMode(GL_PROJECTION); glLoadMatrixf(a_gl(cam.proyeccion(ancho / max(1, alto))).reshape(16))
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()
    glLightfv(GL_LIGHT0, GL_POSITION, (0.4, 0.8, 1.0, 0.0))
    glMultMatrixf(a_gl(cam.vista()).reshape(16))

def _cubo(h):
    glBegin(GL_QUADS)
    for n, vs in _CARAS:
        glNormal3f(*n)
        for v in vs:
            glVertex3f(v[0] * h, v[1] * h, v[2] * h)
    glEnd()

def _base(d):
    a = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
    u = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    n = math.sqrt(sum(c * c for c in u)); u = tuple(c / n for c in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    return u, v

def _cilindro(base, d, r, largo, seg=14):
    u, v = _base(d)
    glBegin(GL_QUAD_STRIP)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg; c, s = math.cos(a), math.sin(a)
        n = tuple(c * u[k] + s * v[k] for k in range(3)); glNormal3f(*n)
        p = tuple(base[k] + r * n[k] for k in range(3))
        glVertex3f(*p); glVertex3f(*(p[k] + largo * d[k] for k in range(3)))
    glEnd()
    tip = tuple(base[k] + largo * d[k] for k in range(3))
    glBegin(GL_TRIANGLE_FAN); glNormal3f(*d); glVertex3f(*tip)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        glVertex3f(*(tip[k] + r * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
    glEnd()

def _disco(base, d, r, seg=14):
    u, v = _base(d)
    c0 = tuple(base[k] + 0.004 * d[k] for k in range(3))
    glBegin(GL_TRIANGLE_FAN); glNormal3f(*d); glVertex3f(*c0)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        glVertex3f(*(c0[k] + r * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
    glEnd()

from numeros import rectangulos
from giros import ZONAS

def _numero_en_cara(texto, n, r, u, color=(0.06, 0.06, 0.08)):
    """Numero con subrayado serigrafiado en el centro de una cara: n normal, r derecha y u arriba de la cara (mundo)."""
    glDisable(GL_LIGHTING); glColor3f(*color)
    glBegin(GL_QUADS)
    for x0, y0, x1, y1 in rectangulos(texto):
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            glVertex3f(*(0.474 * n[i] + x * r[i] + y * u[i] for i in range(3)))
    glEnd(); glEnable(GL_LIGHTING)

def _aristas_cubo(h):
    glBegin(GL_LINES)
    for a in (-h, h):
        for b in (-h, h):
            glVertex3f(-h, a, b); glVertex3f(h, a, b)
            glVertex3f(a, -h, b); glVertex3f(a, h, b)
            glVertex3f(a, b, -h); glVertex3f(a, b, h)
    glEnd()

def _cilindro_alambre(base, d, r, largo, seg=14):
    """Cilindro en alambre: dos circunferencias y cuatro generatrices."""
    u, v = _base(d)
    tip = tuple(base[k] + largo * d[k] for k in range(3))
    for c in (base, tip):
        glBegin(GL_LINE_LOOP)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            glVertex3f(*(c[k] + r * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
        glEnd()
    glBegin(GL_LINES)
    for a in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
        o = tuple(r * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3))
        glVertex3f(*(base[k] + o[k] for k in range(3))); glVertex3f(*(tip[k] + o[k] for k in range(3)))
    glEnd()

def dibujar_pieza(pieza, ri, numero=None, alambre=False):
    """Pieza en el origen, orientada como ri. Solida: tetones en blanco y agujeros en negro. En alambre (wireframe):
    aristas del cubo con el color del tipo de pieza, tetones en blanco y agujeros en gris claro.
    Con numero (texto), lo serigrafia en el centro de cada cara, derecho segun el despliegue de la pieza."""
    if alambre:
        glDisable(GL_LIGHTING); glLineWidth(2.0)
        glColor3f(*COLORES[pieza.tipo]); _aristas_cubo(MITAD)
        for d, (k, l) in pieza.orientada(ri).items():
            if k == 'S':
                continue
            for s in (1, -1):
                base = tuple(d[i] * MITAD + s * 0.25 * l[i] for i in range(3))
                if k == 'P':
                    glColor3f(0.96, 0.96, 0.98); _cilindro_alambre(base, d, 0.09, 0.13)
                else:
                    glColor3f(0.62, 0.62, 0.68); _cilindro_alambre(base, tuple(-c for c in d), 0.10, 0.13)
        glLineWidth(1.0); glEnable(GL_LIGHTING)
    else:
        glColor3f(*COLORES[pieza.tipo]); _cubo(MITAD)
        for d, (k, l) in pieza.orientada(ri).items():
            if k == 'S':
                continue
            for s in (1, -1):
                base = tuple(d[i] * MITAD + s * 0.25 * l[i] for i in range(3))
                if k == 'P':
                    glColor3f(0.96, 0.96, 0.98); _cilindro(base, d, 0.09, 0.13)
                else:
                    glColor3f(0.04, 0.04, 0.06); _disco(base, d, 0.10)
    if numero:
        R = ROTS[ri]
        for c in CARAS:
            n, r, u = RED[c]
            _numero_en_cara(numero, aplicar(R, n), aplicar(R, r), aplicar(R, u),
                            (0.95, 0.95, 0.97) if alambre else (0.06, 0.06, 0.08))

def dibujar_fantasma(ok):
    glDisable(GL_LIGHTING); glDepthMask(GL_FALSE)
    glColor4f(0.2, 0.9, 0.3, 0.30) if ok else glColor4f(0.9, 0.25, 0.25, 0.16)
    _cubo(MITAD)
    glDepthMask(GL_TRUE); glEnable(GL_LIGHTING)

def dibujar_suelo(n):
    c = (n - 1) / 2.0
    glDisable(GL_LIGHTING); glColor3f(0.30, 0.32, 0.38)
    glBegin(GL_LINES)
    y = -c - 0.5
    for i in range(n + 1):
        t = i - 0.5 - c
        glVertex3f(t, y, -c - 0.5); glVertex3f(t, y, c + 0.5)
        glVertex3f(-c - 0.5, y, t); glVertex3f(c + 0.5, y, t)
    glEnd(); glEnable(GL_LIGHTING)

def dibujar_ejes(largo=1.3):
    glDisable(GL_LIGHTING); glLineWidth(2.0)
    glBegin(GL_LINES)
    glColor3f(0.9, 0.3, 0.3); glVertex3f(0, 0, 0); glVertex3f(largo, 0, 0)
    glColor3f(0.3, 0.9, 0.3); glVertex3f(0, 0, 0); glVertex3f(0, largo, 0)
    glColor3f(0.4, 0.5, 1.0); glVertex3f(0, 0, 0); glVertex3f(0, 0, largo)
    glEnd(); glLineWidth(1.0); glEnable(GL_LIGHTING)

_GLIFOS = {'X': [(-1, -1, 1, 1), (-1, 1, 1, -1)],
           'Y': [(-1, 1, 0, 0), (1, 1, 0, 0), (0, 0, 0, -1)],
           'Z': [(-1, 1, 1, 1), (1, 1, -1, -1), (-1, -1, 1, -1)]}

def dibujar_gizmo(cam, ancho, alto, dpr, lado=120):
    """Pequeno eje de coordenadas arriba a la derecha, con los colores X rojo, Y verde, Z azul."""
    s = int(lado * dpr); m = int(8 * dpr)
    glViewport(int(ancho * dpr) - s - m, int(alto * dpr) - s - m, s, s)
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); glOrtho(-1.6, 1.6, -1.6, 1.6, -5, 5)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glDisable(GL_LIGHTING); glDisable(GL_DEPTH_TEST)
    glColor4f(0.0, 0.0, 0.0, 0.28)
    glBegin(GL_TRIANGLE_FAN); glVertex2f(0, 0)
    for i in range(33):
        a = 2 * math.pi * i / 32; glVertex2f(1.55 * math.cos(a), 1.55 * math.sin(a))
    glEnd()
    for nombre, col, vx, vy, vz in sorted(cam.ejes_en_pantalla(), key=lambda e: e[4]):
        alfa = 0.45 + 0.55 * (vz + 1) / 2
        glLineWidth(1.5); glColor4f(0.6, 0.6, 0.65, 0.35)
        glBegin(GL_LINES); glVertex2f(0, 0); glVertex2f(-0.55 * vx, -0.55 * vy); glEnd()
        glLineWidth(3.5); glColor4f(col[0], col[1], col[2], alfa)
        glBegin(GL_LINES); glVertex2f(0, 0); glVertex2f(vx, vy); glEnd()
        glBegin(GL_TRIANGLE_FAN); glVertex2f(vx, vy)
        for i in range(17):
            a = 2 * math.pi * i / 16; glVertex2f(vx + 0.11 * math.cos(a), vy + 0.11 * math.sin(a))
        glEnd()
        cx, cy = vx * 1.32, vy * 1.32
        glLineWidth(2.5); glBegin(GL_LINES)
        for x1, y1, x2, y2 in _GLIFOS[nombre]:
            glVertex2f(cx + 0.11 * x1, cy + 0.14 * y1); glVertex2f(cx + 0.11 * x2, cy + 0.14 * y2)
        glEnd()
    glLineWidth(1.0)
    glEnable(GL_DEPTH_TEST); glEnable(GL_LIGHTING)
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glViewport(0, 0, int(ancho * dpr), int(alto * dpr))

_COL_MARCO = {'lejos': (1.0, 0.85, 0.2), 'encaja': (0.2, 1.0, 0.3), 'noencaja': (1.0, 0.3, 0.3)}
_COL_EJE = [(0.95, 0.30, 0.30), (0.30, 0.85, 0.30), (0.40, 0.55, 1.00)]

def dibujar_marco(estado):
    """Marco de la pieza flotante: amarillo si esta lejos del bloque, verde si encaja aqui, rojo si toca pero no encaja."""
    h = 0.51
    glDisable(GL_LIGHTING); glLineWidth(3.0); glColor3f(*_COL_MARCO[estado])
    glBegin(GL_LINES)
    for a in (-h, h):
        for b in (-h, h):
            glVertex3f(-h, a, b); glVertex3f(h, a, b)
            glVertex3f(a, -h, b); glVertex3f(a, h, b)
            glVertex3f(a, b, -h); glVertex3f(a, b, h)
    glEnd(); glLineWidth(1.0); glEnable(GL_LIGHTING)

def dibujar_flecha(f):
    """Flecha de giro sobre una cara (coordenadas del mundo). El color es el del eje alrededor del que gira."""
    t, w, c = f['t'], f['w'], f['c']
    def P(a, b):
        return (c[0] + a * t[0] + b * w[0], c[1] + a * t[1] + b * w[1], c[2] + a * t[2] + b * w[2])
    col = _COL_EJE[f['eje']]
    glDisable(GL_LIGHTING); glColor4f(col[0], col[1], col[2], 0.95)
    glBegin(GL_QUADS)
    for a, b in ((-0.17, -0.045), (0.04, -0.045), (0.04, 0.045), (-0.17, 0.045)):
        glVertex3f(*P(a, b))
    glEnd()
    glBegin(GL_TRIANGLES)
    for a, b in ((0.04, -0.11), (0.17, 0.0), (0.04, 0.11)):
        glVertex3f(*P(a, b))
    glEnd()
    glEnable(GL_LIGHTING)

def _cono(base, d, r, largo, seg=14):
    u, v = _base(d)
    tip = tuple(base[k] + largo * d[k] for k in range(3))
    glBegin(GL_TRIANGLE_FAN); glNormal3f(*d); glVertex3f(*tip)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        n = tuple(math.cos(a) * u[k] + math.sin(a) * v[k] for k in range(3))
        glNormal3f(*(n[k] + 0.5 * d[k] for k in range(3)))
        glVertex3f(*(base[k] + r * n[k] for k in range(3)))
    glEnd()

def dibujar_flecha_mover(f, activo):
    """Flecha de desplazamiento junto a una cara de la pieza flotante. Gris si en esa direccion no se puede mover."""
    d = f['d']
    glColor3f(*(_COL_EJE[f['eje']] if activo else (0.42, 0.42, 0.46)))
    _cilindro(f['ini'], d, 0.045, 0.20)
    _cono(tuple(f['ini'][k] + 0.20 * d[k] for k in range(3)), d, 0.12, 0.22)

def dibujar_giros_bloque(ancho, alto, dpr, activo):
    """Tres iconos de flecha circular arriba a la izquierda del tablero (X rojo, Y verde, Z azul): giran todo el bloque 90 grados."""
    for eje, (x, y, w, h) in enumerate(ZONAS):
        glViewport(int(x * dpr), int((alto - y - h) * dpr), int(w * dpr), int(h * dpr))
        glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); glOrtho(-1.3, 1.3, -1.3, 1.3, -5, 5)
        glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
        glDisable(GL_LIGHTING); glDisable(GL_DEPTH_TEST)
        col = _COL_EJE[eje] if activo else (0.55, 0.55, 0.6)
        alfa = 1.0 if activo else 0.45
        glColor4f(0.0, 0.0, 0.0, 0.32)
        glBegin(GL_TRIANGLE_FAN); glVertex2f(0, 0)
        for i in range(33):
            a = 2 * math.pi * i / 32; glVertex2f(1.25 * math.cos(a), 1.25 * math.sin(a))
        glEnd()
        glColor4f(col[0], col[1], col[2], alfa); glLineWidth(3.5)
        a0, a1 = math.radians(140), math.radians(-150)                      # el angulo disminuye: sentido de las agujas del reloj
        glBegin(GL_LINE_STRIP)
        for i in range(25):
            a = a0 + (a1 - a0) * i / 24; glVertex2f(0.78 * math.cos(a), 0.78 * math.sin(a))
        glEnd()
        px, py = 0.78 * math.cos(a1), 0.78 * math.sin(a1)                  # punta de flecha en el extremo, sentido horario
        tx, ty = math.sin(a1), -math.cos(a1); nx, ny = math.cos(a1), math.sin(a1)
        glBegin(GL_TRIANGLES)
        glVertex2f(px + 0.34 * tx, py + 0.34 * ty)
        glVertex2f(px + 0.24 * nx, py + 0.24 * ny); glVertex2f(px - 0.24 * nx, py - 0.24 * ny)
        glEnd()
        glLineWidth(2.5); glBegin(GL_LINES)
        for x1, y1, x2, y2 in _GLIFOS['XYZ'[eje]]:
            glVertex2f(0.24 * x1, 0.30 * y1); glVertex2f(0.24 * x2, 0.30 * y2)
        glEnd()
        glLineWidth(1.0); glEnable(GL_DEPTH_TEST); glEnable(GL_LIGHTING)
        glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glViewport(0, 0, int(ancho * dpr), int(alto * dpr))

def dibujar_flecha_vertice(f):
    """Flecha circular junto a un vertice del cubo: arco de 270 grados alrededor de la diagonal del vertice, en el sentido de las
    agujas del reloj visto desde el vertice hacia el centro (el angulo disminuye a lo largo del arco)."""
    c, u, w, r = f['c'], f['u'], f['w'], f['r']
    def P(a, rr=r):
        return tuple(c[k] + rr * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3))
    a0, a1 = math.radians(150), math.radians(-120)
    glDisable(GL_LIGHTING); glColor3f(1.0, 0.80, 0.20); glLineWidth(3.0)
    glBegin(GL_LINE_STRIP)
    for i in range(25):
        glVertex3f(*P(a0 + (a1 - a0) * i / 24))
    glEnd()
    p = P(a1)
    t = tuple(math.sin(a1) * u[k] - math.cos(a1) * w[k] for k in range(3))          # direccion de avance (angulo decreciente)
    n = tuple(math.cos(a1) * u[k] + math.sin(a1) * w[k] for k in range(3))
    glBegin(GL_TRIANGLES)
    glVertex3f(*(p[k] + 0.14 * t[k] for k in range(3)))
    glVertex3f(*(p[k] + 0.08 * n[k] for k in range(3))); glVertex3f(*(p[k] - 0.08 * n[k] for k in range(3)))
    glEnd()
    glLineWidth(1.0); glEnable(GL_LIGHTING)


# ---------------------------------------------------------------- malla del disenador de piezas STL
_COL_CLASE = {1: (0.96, 0.96, 0.98), 2: (0.34, 0.36, 0.42)}        # tetones (blanco) y paredes de los agujeros (gris oscuro)
_COL_ARISTA = {1: (0.96, 0.96, 0.98), 2: (0.62, 0.62, 0.68)}

def matriz_rotacion(R):
    """Matriz 4x4 (en orden de columnas, para glMultMatrixf) de una rotacion 3x3."""
    return [R[0][0], R[1][0], R[2][0], 0, R[0][1], R[1][1], R[2][1], 0, R[0][2], R[1][2], R[2][2], 0, 0, 0, 0, 1]

def dibujar_malla(mv, alambre, color_cuerpo):
    """Malla preparada por diseno.preparar_malla (cubo de lado 1). Solida con iluminacion, o en alambre con las aristas visibles:
    las del cubo con el color del tipo de pieza, los tetones en blanco y los agujeros en gris."""
    if alambre:
        glDisable(GL_LIGHTING); glLineWidth(1.6)
        glBegin(GL_LINES)
        for a, b, k in mv['aristas']:
            glColor3f(*(color_cuerpo if k == 0 else _COL_ARISTA[k]))
            glVertex3f(*a); glVertex3f(*b)
        glEnd(); glLineWidth(1.0); glEnable(GL_LIGHTING)
    else:
        glBegin(GL_TRIANGLES)
        for (a, b, c), n, k in zip(mv['tris'], mv['normales'], mv['clases']):
            glColor3f(*(color_cuerpo if k == 0 else _COL_CLASE[k])); glNormal3f(*n)
            glVertex3f(*a); glVertex3f(*b); glVertex3f(*c)
        glEnd()
