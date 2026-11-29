"""Logica del disenador de piezas para impresion 3D (sin Qt, para poder probarla sin pantalla).

Todo el diseno se hace sobre la pieza 21.Cara.01, que representa bien las distancias mas delicadas; las medidas valen para las 27 piezas.
"""
import json, math, os
import generar_stl as g
import planos
from modelo import cargar, ROT_INDICE

PIEZA_ID = 'P02'                 # 21.Cara.01
ORI0 = ROT_INDICE[((1, 0, 0), (0, 1, 0), (0, 0, 1))]
RUTA_CONFIG = os.path.join(os.path.expanduser('~'), '.rompecabezas_cubos', 'diseno.json')

DEFECTO = {'lado': 30.0, 'radio_teton': 2.7, 'largo_teton': 3.0, 'holgura': 0.2, 'prof_extra': 0.4, 'segmentos': 32,
           'desplazamiento_auto': True, 'desplazamiento': 7.5}

# clave, etiqueta, unidad, minimo, maximo, paso, decimales, ayuda
PARAMETROS = [
    ('lado', 'Lado del cubo', 'mm', 20.0, 60.0, 0.5, 1,
     'Medida de cada arista del cubo. Con las medidas por defecto se recomienda 30 mm; por debajo de unos 30 mm hay que reducir también los tetones.'),
    ('desplazamiento', 'Separación al centro de la cara', 'mm', 2.0, 25.0, 0.1, 2,
     'Distancia horizontal y vertical desde el centro de la cara hasta el centro de cada tetón o agujero (están en una diagonal). Automática: un cuarto del lado.'),
    ('radio_teton', 'Radio del tetón', 'mm', 1.0, 6.0, 0.05, 2,
     'Radio de cada tetón (el diámetro es el doble).'),
    ('largo_teton', 'Largo del tetón', 'mm', 1.0, 8.0, 0.1, 2,
     'Cuánto sobresale cada tetón de la cara. Más largo agarra más, pero deja menos pared entre los agujeros.'),
    ('holgura', 'Holgura tetón-agujero', 'mm', 0.0, 1.0, 0.05, 2,
     'Diferencia de radio entre agujero y tetón. Si las piezas quedan muy duras sube; si quedan sueltas, baja. Con impresión FDM suele estar entre 0,1 y 0,3 mm.'),
    ('prof_extra', 'Profundidad extra del agujero', 'mm', 0.1, 2.0, 0.1, 2,
     'Lo que sobra de profundidad en el agujero respecto al largo del tetón, para que las piezas asienten del todo.'),
    ('segmentos', 'Segmentos de los círculos', '', 12, 64, 4, 0,
     'Lados del polígono que aproxima cada círculo. Más segmentos = círculos más finos y archivos más grandes (32 va bien).'),
]

class Diseno:
    def __init__(self, piezas=None):
        if piezas is None:
            piezas, _ = cargar()
        self.piezas = piezas
        self.pieza = piezas[PIEZA_ID]
        assert self.pieza.nombre == '21.Cara.01', self.pieza.nombre
        self.valores = dict(DEFECTO)
        self.ori = ORI0
        self.alambre = False                 # False: sólido (por defecto); True: wireframe
        self._cache = None
    # ---- medidas
    def medidas(self):
        v = self.valores
        return g.Medidas(float(v['lado']), float(v['radio_teton']), float(v['largo_teton']), float(v['holgura']), float(v['prof_extra']),
                         int(v['segmentos']), None if v['desplazamiento_auto'] else float(v['desplazamiento']))
    def poner(self, clave, valor):
        if clave == 'desplazamiento_auto':
            self.valores[clave] = bool(valor)
        elif clave == 'segmentos':
            self.valores[clave] = int(valor)
        else:
            self.valores[clave] = float(valor)
        if self.valores['desplazamiento_auto']:
            self.valores['desplazamiento'] = round(0.25 * self.valores['lado'], 4)       # se muestra el valor automatico
        self._cache = None
    def defecto(self):
        self.valores = dict(DEFECTO); self._cache = None
    def errores(self):
        return self.medidas().errores()
    def avisos(self):
        m = self.medidas()
        a = list(m.avisos())
        if not m.errores():
            if not 0.05 <= m.holgura <= 0.6: a.append('La holgura de %s mm es muy distinta de lo habitual en FDM (0,1 a 0,3 mm).' % ('%.2f' % m.holgura))
            if m.lt < 2.0: a.append('Tetones de menos de 2 mm de largo agarran poco.')
        return a
    def derivados(self):
        """Valores que salen de las medidas, para mostrarlos al lado de las opciones."""
        m = self.medidas()
        d = {'radio_agujero': m.rh, 'profundidad_agujero': m.ph, 'separacion': m.desp, 'diametro_teton': 2 * m.rt, 'diametro_agujero': 2 * m.rh}
        if not m.errores():
            d['pared_agujeros'] = m.pared_agujeros()
            d['volumen'] = g.volumen_esperado(self.pieza, m)
        return d
    # ---- vistas
    def malla_vista(self):
        """Malla de la pieza normalizada (cubo de lado 1 centrado en el origen) para la vista 3D, o None si las medidas no son validas."""
        if self.errores():
            return None
        if self._cache is None:
            self._cache = preparar_malla(g.construir(self.pieza, self.medidas()), self.valores['lado'])
        return self._cache
    def planta(self):
        return planos.planta(self.pieza, self.medidas())
    def detalle(self):
        return planos.detalle(self.medidas())
    # ---- configuracion
    def a_dict(self):
        d = dict(self.valores)
        return {'version': 1, 'tipo': 'diseno_stl', 'medidas': d, 'vista': {'alambre': self.alambre}}
    def de_dict(self, d):
        if not isinstance(d, dict) or d.get('tipo') != 'diseno_stl' or not isinstance(d.get('medidas'), dict):
            raise ValueError('El archivo no es una configuración de diseño de piezas.')
        nuevo = dict(DEFECTO)
        for k in DEFECTO:
            if k in d['medidas']:
                nuevo[k] = d['medidas'][k]
        try:
            nuevo = {'lado': float(nuevo['lado']), 'radio_teton': float(nuevo['radio_teton']), 'largo_teton': float(nuevo['largo_teton']),
                     'holgura': float(nuevo['holgura']), 'prof_extra': float(nuevo['prof_extra']), 'segmentos': int(nuevo['segmentos']),
                     'desplazamiento_auto': bool(nuevo['desplazamiento_auto']), 'desplazamiento': float(nuevo['desplazamiento'])}
        except (TypeError, ValueError):
            raise ValueError('La configuración tiene valores que no son números.')
        self.valores = nuevo; self._cache = None
        self.alambre = bool(d.get('vista', {}).get('alambre', False))
    def guardar(self, ruta):
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(self.a_dict(), f, ensure_ascii=False, indent=1)
    def cargar(self, ruta):
        with open(ruta, encoding='utf-8') as f:
            try:
                d = json.load(f)
            except ValueError:
                raise ValueError('El archivo no se puede leer como configuración.')
        self.de_dict(d)
    # ---- generacion
    def generar(self, carpeta, progreso=None):
        """Genera los 27 STL de las piezas y los 2 bloques de prueba en `carpeta`. Devuelve las rutas escritas."""
        return g.generar_todo(self.medidas(), carpeta, self.piezas, progreso)

def _normal(a, b, c):
    n = g.cruz3(g.sub(b, a), g.sub(c, a)); l = math.sqrt(g.dot(n, n)) or 1.0
    return (n[0] / l, n[1] / l, n[2] / l)

def preparar_malla(mesh, lado):
    """Datos para dibujar: triangulos normalizados con su normal y su clase (0 cara del cubo, 1 tetón, 2 agujero) y las aristas
    visibles (las que separan caras con un angulo de mas de 10 grados), tambien con su clase."""
    h = lado / 2.0; eps = 1e-4
    V = [(x / lado, y / lado, z / lado) for x, y, z in mesh.v]
    def clase(i):
        p = mesh.v[i]; m = max(abs(p[0]), abs(p[1]), abs(p[2]))
        return 1 if m > h + eps else (2 if m < h - eps else 0)
    cv = [clase(i) for i in range(len(mesh.v))]
    tris, normales, clases = [], [], []
    aristas = {}
    for ia, ib, ic in mesh.t:
        n = _normal(V[ia], V[ib], V[ic])
        k = 1 if 1 in (cv[ia], cv[ib], cv[ic]) else (2 if 2 in (cv[ia], cv[ib], cv[ic]) else 0)
        tris.append((V[ia], V[ib], V[ic])); normales.append(n); clases.append(k)
        for a, b in ((ia, ib), (ib, ic), (ic, ia)):
            aristas.setdefault((min(a, b), max(a, b)), []).append(n)
    lineas = []
    cos10 = math.cos(math.radians(10))
    for (a, b), ns in aristas.items():
        if len(ns) == 1 or g.dot(ns[0], ns[1]) < cos10:
            k = 1 if 1 in (cv[a], cv[b]) else (2 if 2 in (cv[a], cv[b]) else 0)
            lineas.append((V[a], V[b], k))
    return {'tris': tris, 'normales': normales, 'clases': clases, 'aristas': lineas}
