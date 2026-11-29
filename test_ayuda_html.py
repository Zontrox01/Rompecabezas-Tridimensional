"""Pruebas de las dos guias (ayuda.html para el jugador y ayuda_diseno.html para el diseñador), sin navegador: python test_ayuda_html.py"""
import os, re, xml.etree.ElementTree as ET
from html.parser import HTMLParser
import acerca

AQUI = os.path.dirname(os.path.abspath(__file__))
VACIAS = {'meta', 'br', 'hr', 'img', 'link', 'input'}
SVG_TAGS = {'rect', 'circle', 'line', 'polygon', 'polyline', 'path', 'text', 'g', 'svg'}

class Revisor(HTMLParser):
    def __init__(self):
        super().__init__(); self.pila = []; self.ids = set(); self.enlaces = []; self.errores = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag == 'a' and a.get('href', '').startswith('#'): self.enlaces.append(a['href'][1:])
        if tag not in VACIAS and tag not in SVG_TAGS: self.pila.append(tag)
    def handle_startendtag(self, tag, attrs): pass
    def handle_endtag(self, tag):
        if tag in SVG_TAGS: return
        if not self.pila or self.pila[-1] != tag: self.errores.append((tag, list(self.pila[-3:])))
        else: self.pila.pop()

def texto_visible(html):
    t = re.sub(r'<style.*?</style>', ' ', html, flags=re.S); t = re.sub(r'<svg.*?</svg>', ' ', t, flags=re.S)
    return re.sub(r'<[^>]+>', ' ', t)

def revisar(nombre, prohibidas, temas, minimo_svg):
    html = open(os.path.join(AQUI, nombre), encoding='utf-8').read()
    r = Revisor(); r.feed(html)
    assert not r.errores and not r.pila, (nombre, r.errores[:3], r.pila)
    svgs = re.findall(r'<svg .*?</svg>', html, re.S)
    assert len(svgs) >= minimo_svg, (nombre, len(svgs))
    for s in svgs: ET.fromstring(s)
    assert r.enlaces and all(e in r.ids for e in r.enlaces), [e for e in r.enlaces if e not in r.ids]
    texto = texto_visible(html)
    malas = [p for p in prohibidas if p in texto]; assert not malas, (nombre, malas)
    assert 'Versión %s' % acerca.VERSION in texto and acerca.AUTOR in texto and ('href="%s"' % acerca.ENLACE) in html
    assert 'Juego ›' not in texto and 'menú Juego' not in texto and 'Opciones del menú Juego' not in texto, 'el menu Juego se llama ahora Preferencias'
    for tema in temas: assert tema.lower() in texto.lower(), (nombre, tema)
    print('%s: HTML bien formado, %d ilustraciones SVG validas, %d enlaces internos validos, enfoque correcto y datos de Acerca de coherentes: OK' % (nombre, len(svgs), len(set(r.enlaces))))
    return html, texto

# ---- guia del jugador
PROHIBIDAS_JUGADOR = ['PySide', 'Python', 'OpenGL', '.py', '.json', 'STL', 'README', 'FILES', 'requirements', 'pip ', 'código', 'programación', 'instalar', 'piezas.json',
                      'test_', 'solver', 'A y C', 'A con T', 'C con G', 'tetones A']
_, t = revisar('ayuda.html', PROHIBIDAS_JUGADOR, ['objetivo', 'tetones', 'agujeros', 'Pasar pieza al tablero', 'Intro', 'Esc', 'marco', 'celda verde', 'clic derecho',
                                                     'wireframe', 'solución', 'Guardar sesión', 'Cargar sesión', 'vértice', 'agujas del reloj', 'Girar todo el bloque',
                                                     'Preguntas frecuentes', 'Enhorabuena', 'Preferencias', 'Diseño impresión 3D'], 14)
for n in ('2x2x2', '2x2x3', '2x3x3', '3x3x3'): assert n in t
assert '3x2x2' not in t and '3x3x2' not in t
# ---- guia del diseñador
PROHIBIDAS_DISENO = ['PySide', 'Python', 'OpenGL', '.py', 'README', 'FILES', 'requirements', 'pip ', 'programación', 'piezas.json', 'test_', 'A y C', 'A con T']
_, t = revisar('ayuda_diseno.html', PROHIBIDAS_DISENO, ['21.Cara.01', 'Opciones de diseño', 'Vista 3D de la pieza', 'Vista de las piezas y detalle', 'Guardar configuración',
                                                         'Cargar configuración', 'Generar archivos STL', 'Volver al juego', 'Mostrar Wireframe', 'holgura', 'bloques de prueba',
                                                         'carpeta', 'milímetros', 'wireframe', 'Preguntas frecuentes', 'Preferencias', '29'], 6)
print('TODO OK')
