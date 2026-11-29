import numpy as np
from camara import *
c = Camara(objetivo=(1, 2, 3), distancia=10, yaw=40, pitch=20)
o, d = c.rayo(400, 300, 800, 600)
# el rayo del centro de la pantalla pasa por el objetivo
t = np.dot(c.objetivo - o, d); punto = o + t * d
assert np.linalg.norm(punto - c.objetivo) < 1e-6, punto
# un cubo centrado en el objetivo es alcanzado; uno apartado, no
assert rayo_caja(o, d, c.objetivo - 0.5, c.objetivo + 0.5) is not None
assert rayo_caja(o, d, c.objetivo + 5, c.objetivo + 6) is None
# la proyeccion lleva el objetivo al centro (x=0,y=0)
v = c.proyeccion(800 / 600) @ c.vista() @ np.array([*c.objetivo, 1.0]); v = v[:3] / v[3]
assert abs(v[0]) < 1e-9 and abs(v[1]) < 1e-9
# un punto a la derecha del objetivo (en pantalla) cae en x>0
s = np.cross(c.objetivo - c.posicion(), [0, 1, 0]); s /= np.linalg.norm(s)
v = c.proyeccion(800 / 600) @ c.vista() @ np.array([*(c.objetivo + s), 1.0]); assert v[0] / v[3] > 0
print('camara y picking: OK')

# gizmo: con la camara de frente, X va a la derecha, Y arriba y Z hacia el observador
f = Camara(yaw=0, pitch=0)
e = {n: (vx, vy, vz) for n, _, vx, vy, vz in f.ejes_en_pantalla()}
assert np.allclose(e['X'], (1, 0, 0), atol=1e-9) and np.allclose(e['Y'], (0, 1, 0), atol=1e-9) and np.allclose(e['Z'], (0, 0, 1), atol=1e-9), e
g = Camara(yaw=90, pitch=0)       # desde la derecha: Z pasa a ir hacia la izquierda... y X hacia el observador
e = {n: (vx, vy, vz) for n, _, vx, vy, vz in g.ejes_en_pantalla()}
assert abs(e['X'][2] - 1) < 1e-9 and abs(e['Z'][0] + 1) < 1e-9, e
print('gizmo de ejes: OK')

# anillo (flechas de vertice): responde en el arco, no en el hueco del centro ni lejos
import math
o = np.array([0.0, 0.0, 10.0]); d = np.array([0.0, 0.0, -1.0]); c = (0, 0, 0); n = (0, 0, 1)
o_arco = np.array([0.2, 0.0, 10.0]); o_centro = np.array([0.0, 0.0, 10.0]); o_lejos = np.array([0.6, 0.0, 10.0])
assert abs(rayo_anillo(o_arco, d, c, n, 0.2, 0.08) - 10.0) < 1e-9
assert rayo_anillo(o_centro, d, c, n, 0.2, 0.08) is None and rayo_anillo(o_lejos, d, c, n, 0.2, 0.08) is None
assert rayo_anillo(o_arco, np.array([1.0, 0.0, 0.0]), c, n, 0.2, 0.08) is None          # rayo paralelo al plano
assert rayo_anillo(np.array([0.2, 0.0, -10.0]), d, c, n, 0.2, 0.08) is None             # el anillo queda detras
print('anillo de las flechas de vertice: OK')
