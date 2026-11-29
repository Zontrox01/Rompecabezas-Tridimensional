"""Dibujos tecnicos de la pieza en alambre (wireframe), sin Qt: se usan en la ventana de diseno y se pueden pasar a SVG.

Un dibujo es una lista de primitivas en milimetros, con el eje y hacia abajo (como en pantalla):
    ('l', x1, y1, x2, y2, estilo)            linea
    ('r', x, y, ancho, alto, estilo)         rectangulo
    ('c', cx, cy, radio, estilo)             circunferencia
    ('t', x, y, texto, ancla, tamano, estilo)  texto (ancla 'i' izquierda, 'm' centro, 'd' derecha; tamano en pixeles)
Estilos: 'cara', 'teton', 'agujero', 'cota', 'eje', 'texto', 'suave'.
"""
import math
from modelo import RED, CARAS, NOMBRE_CARA

COLOR = {'cara': '#4d8ce6', 'teton': '#f6f6f8', 'agujero': '#9aa3b5', 'cota': '#ffcc33', 'eje': '#6a7288', 'texto': '#dfe3ee', 'suave': '#9aa3b5'}
POSICION = {'c3': (0, 1), 'c5': (1, 1), 'c4': (2, 1), 'c6': (3, 1), 'c1': (1, 0), 'c2': (1, 2)}      # despliegue en cruz
ORDEN_REFERENCIA = ['c5', 'c3', 'c4', 'c6', 'c1', 'c2']

def _num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') if abs(v - round(v)) > 1e-9 else '%d' % round(v)

def _flecha(p, x1, y1, x2, y2, estilo='cota', cab=0.7):
    """Linea con punta de flecha en los dos extremos."""
    p.append(('l', x1, y1, x2, y2, estilo))
    ang = math.atan2(y2 - y1, x2 - x1)
    for (x, y, s) in ((x1, y1, 1), (x2, y2, -1)):
        for d in (0.35, -0.35):
            p.append(('l', x, y, x + s * cab * math.cos(ang + d), y + s * cab * math.sin(ang + d), estilo))

def planta(pieza, m):
    """Las seis caras de la pieza vistas en planta (de frente), en el despliegue en cruz, con sus tetones y agujeros."""
    L = m.lado; cw, ch = L + 12, L + 18; top = 20
    p = []
    cabecera = [('Lado del cubo %s mm' % _num(L)), ('tetón Ø %s mm · agujero Ø %s mm · separación al centro %s mm' % (_num(2 * m.rt), _num(2 * m.rh), _num(m.desp)))]
    p.append(('t', 0, 4, cabecera[0], 'i', 13, 'texto')); p.append(('t', 0, 14, cabecera[1], 'i', 12, 'suave'))
    referencia = next((c for c in ORDEN_REFERENCIA if pieza.local[RED[c][0]][0] != 'S'), None)
    for c in CARAS:
        col, fila = POSICION[c]; x0, y0 = col * cw, top + fila * ch; cx, cy = x0 + L / 2, y0 + L / 2
        n, r, u = RED[c]; kind, linea = pieza.local[n]
        p.append(('r', x0, y0, L, L, 'cara'))
        p.append(('l', cx - 1.5, cy, cx + 1.5, cy, 'eje')); p.append(('l', cx, cy - 1.5, cx, cy + 1.5, 'eje'))
        estado = 'lisa'
        if kind != 'S':
            estilo = 'teton' if kind == 'P' else 'agujero'
            rad = m.rt if kind == 'P' else m.rh
            estado = ('2 tetones Ø %s' if kind == 'P' else '2 agujeros Ø %s') % _num(2 * rad)
            off = [m.desp * co for co in linea]
            fx, fy = sum(off[i] * r[i] for i in range(3)), sum(off[i] * u[i] for i in range(3))
            for s in (1, -1):
                px, py = cx + s * fx, cy - s * fy
                p.append(('c', px, py, rad, estilo)); p.append(('l', px - 0.8, py, px + 0.8, py, estilo)); p.append(('l', px, py - 0.8, px, py + 0.8, estilo))
            if c == referencia:                         # cotas de la separacion al centro en la cara de referencia
                px, py = cx + fx, cy - fy
                p.append(('l', cx, cy, px, cy, 'cota')); p.append(('l', px, cy, px, py, 'cota'))
                p.append(('t', (cx + px) / 2, cy + (3.2 if fy > 0 else -1.4), _num(abs(fx)), 'm', 11, 'cota'))
                p.append(('t', px + (1.2 if fx > 0 else -1.2), (cy + py) / 2, _num(abs(fy)), 'i' if fx > 0 else 'd', 11, 'cota'))
        p.append(('t', cx, y0 + L + 5.5, NOMBRE_CARA[c], 'm', 13, 'texto')); p.append(('t', cx, y0 + L + 11, estado, 'm', 12, 'suave'))
    return p

def detalle(m):
    """Ampliacion del encaje: corte por el eje de un tetón metido en un agujero (dos piezas en contacto), con sus cotas."""
    rt, rh, lt, ph = m.rt, m.rh, m.lt, m.ph
    X0, X1 = 3.4, ph + 3.4; Hh = rh + 3.2
    p = []
    zz = lambda x, sx: [('l', x, -Hh, x + sx, -Hh / 2, 'cara'), ('l', x + sx, -Hh / 2, x - sx, 0, 'cara'), ('l', x - sx, 0, x + sx, Hh / 2, 'cara'), ('l', x + sx, Hh / 2, x, Hh, 'cara')]
    # pieza con el tetón (izquierda) y pieza con el agujero (derecha); la linea de rotura es solo un recurso del dibujo
    p += [('l', -X0, -Hh, 0, -Hh, 'cara'), ('l', 0, -Hh, 0, -rt, 'cara'), ('l', 0, -rt, lt, -rt, 'teton'), ('l', lt, -rt, lt, rt, 'teton'),
          ('l', lt, rt, 0, rt, 'teton'), ('l', 0, rt, 0, Hh, 'cara'), ('l', 0, Hh, -X0, Hh, 'cara')] + zz(-X0, 0.35)
    p += [('l', 0, -Hh, X1, -Hh, 'cara'), ('l', 0, -Hh, 0, -rh, 'cara'), ('l', 0, -rh, ph, -rh, 'agujero'), ('l', ph, -rh, ph, rh, 'agujero'),
          ('l', ph, rh, 0, rh, 'agujero'), ('l', 0, rh, 0, Hh, 'cara'), ('l', X1, Hh, 0, Hh, 'cara')] + zz(X1, 0.35)
    p.append(('l', -X0 - 0.6, 0, X1 + 0.6, 0, 'eje'))
    # cotas horizontales (debajo): largo del tetón y profundidad del agujero
    y1, y2 = Hh + 2.0, Hh + 4.6
    p += [('l', 0, Hh, 0, y2 + 0.5, 'eje'), ('l', lt, Hh, lt, y1 + 0.5, 'eje'), ('l', ph, Hh, ph, y2 + 0.5, 'eje')]
    _flecha(p, 0, y1, lt, y1, 'cota', 0.45); p.append(('t', lt / 2, y1 + 1.35, 'largo del tetón %s' % _num(lt), 'm', 12, 'cota'))
    _flecha(p, 0, y2, ph, y2, 'cota', 0.45); p.append(('t', ph / 2, y2 + 1.35, 'profundidad del agujero %s' % _num(ph), 'm', 12, 'cota'))
    # diametros (arriba, con linea de referencia)
    ya, yb = -Hh - 1.6, -Hh - 3.4
    p.append(('l', lt * 0.5, -rt, lt * 0.5, ya + 0.3, 'eje')); p.append(('t', lt * 0.5 - 0.3, ya, 'tetón Ø %s' % _num(2 * rt), 'd', 12, 'cota'))
    p.append(('l', ph * 0.78, -rh, ph * 0.78, yb + 0.3, 'eje')); p.append(('t', ph * 0.78 + 0.3, yb, 'agujero Ø %s' % _num(2 * rh), 'i', 12, 'cota'))
    # holgura (entre el tetón y la pared del agujero) y profundidad extra (entre la punta y el fondo)
    p.append(('l', lt * 0.3, rt + (rh - rt) / 2, -1.2, rt + 1.7, 'eje')); p.append(('t', -1.3, rt + 1.9, 'holgura %s' % _num(m.holgura), 'd', 12, 'cota'))
    _flecha(p, lt, 0, ph, 0, 'cota', 0.3); p.append(('t', ph + 0.7, -0.3, 'extra %s' % _num(ph - lt), 'i', 12, 'cota'))
    p.append(('t', 0, -Hh - 5.4, 'izquierda: pieza con tetón · derecha: pieza con agujero', 'm', 12, 'suave'))
    return p

def caja(prims, esc=None):
    """(xmin, ymin, xmax, ymax) en mm. Si se da la escala (px/mm), los textos cuentan con su ancho real en pantalla."""
    xs, ys = [], []
    for q in prims:
        if q[0] == 'l': xs += [q[1], q[3]]; ys += [q[2], q[4]]
        elif q[0] == 'r': xs += [q[1], q[1] + q[3]]; ys += [q[2], q[2] + q[4]]
        elif q[0] == 'c': xs += [q[1] - q[3], q[1] + q[3]]; ys += [q[2] - q[3], q[2] + q[3]]
        else:
            xs.append(q[1]); ys.append(q[2])
            if esc:
                w = len(q[3]) * q[5] * 0.56 / esc; h = q[5] / esc
                xs += {'m': [q[1] - w / 2, q[1] + w / 2], 'i': [q[1] + w], 'd': [q[1] - w]}[q[4]]; ys += [q[2] - h]
    return min(xs), min(ys), max(xs), max(ys)

def ajuste(prims, ancho, alto, margen=14):
    """(escala px/mm, desplazamiento x, desplazamiento y) para encajar el dibujo, con sus textos, en ancho x alto pixeles."""
    esc = None
    for _ in range(6):
        x0, y0, x1, y1 = caja(prims, esc)
        nueva = min((ancho - 2 * margen) / max(x1 - x0, 1e-6), (alto - 2 * margen) / max(y1 - y0, 1e-6))
        if esc and abs(nueva - esc) < 1e-3: esc = nueva; break
        esc = nueva
    x0, y0, x1, y1 = caja(prims, esc)
    return esc, (ancho - (x1 - x0) * esc) / 2 - x0 * esc, (alto - (y1 - y0) * esc) / 2 - y0 * esc

def a_svg(prims, ancho=900, alto=520, margen=14, fondo='#14161c'):
    """Convierte un dibujo a SVG (para comprobarlo y para las guias)."""
    esc, ox, oy = ajuste(prims, ancho, alto, margen)
    X = lambda v: '%.2f' % (ox + v * esc); Y = lambda v: '%.2f' % (oy + v * esc)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" style="max-width:100%%;height:auto"><rect width="%d" height="%d" rx="8" fill="%s"/>' % (ancho, alto, ancho, alto, fondo)]
    for q in prims:
        e = q[-1]; col = COLOR[e]
        dash = ' stroke-dasharray="5 4"' if e == 'eje' else ''
        if q[0] == 'l': out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.4"%s/>' % (X(q[1]), Y(q[2]), X(q[3]), Y(q[4]), col, dash))
        elif q[0] == 'r': out.append('<rect x="%s" y="%s" width="%.2f" height="%.2f" fill="none" stroke="%s" stroke-width="1.4"/>' % (X(q[1]), Y(q[2]), q[3] * esc, q[4] * esc, col))
        elif q[0] == 'c': out.append('<circle cx="%s" cy="%s" r="%.2f" fill="none" stroke="%s" stroke-width="1.4"/>' % (X(q[1]), Y(q[2]), q[3] * esc, col))
        else:
            anc = {'i': 'start', 'm': 'middle', 'd': 'end'}[q[4]]
            txt = q[3].replace('&', '&amp;').replace('<', '&lt;')
            out.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s" font-family="system-ui,Segoe UI,sans-serif">%s</text>' % (X(q[1]), Y(q[2]), q[5], col, anc, txt))
    out.append('</svg>')
    return ''.join(out)
