"""Camara orbital y calculos de pantalla (sin OpenGL, comprobables con numpy)."""
import math
import numpy as np

class Camara:
    def __init__(self, objetivo=(0, 0, 0), distancia=8.0, yaw=35.0, pitch=25.0):
        self.objetivo = np.array(objetivo, dtype=float)
        self.distancia = distancia
        self.yaw = yaw
        self.pitch = pitch
    def posicion(self):
        y, p = math.radians(self.yaw), math.radians(self.pitch)
        d = self.distancia
        return self.objetivo + d * np.array([math.cos(p) * math.sin(y), math.sin(p), math.cos(p) * math.cos(y)])
    def vista(self):
        ojo = self.posicion(); f = self.objetivo - ojo; f /= np.linalg.norm(f)
        arriba = np.array([0.0, 1.0, 0.0])
        s = np.cross(f, arriba); s /= np.linalg.norm(s)
        u = np.cross(s, f)
        M = np.identity(4)
        M[0, :3], M[1, :3], M[2, :3] = s, u, -f
        M[:3, 3] = -M[:3, :3] @ ojo
        return M
    def proyeccion(self, aspecto, fov=45.0, cerca=0.1, lejos=200.0):
        t = 1.0 / math.tan(math.radians(fov) / 2)
        P = np.zeros((4, 4))
        P[0, 0] = t / aspecto; P[1, 1] = t
        P[2, 2] = (lejos + cerca) / (cerca - lejos); P[2, 3] = 2 * lejos * cerca / (cerca - lejos)
        P[3, 2] = -1.0
        return P
    def rayo(self, mx, my, ancho, alto):
        """Rayo (origen, direccion) del pixel (mx, my) con el origen arriba a la izquierda."""
        inv = np.linalg.inv(self.proyeccion(ancho / alto) @ self.vista())
        nx, ny = 2.0 * mx / ancho - 1.0, 1.0 - 2.0 * my / alto
        a = inv @ np.array([nx, ny, -1.0, 1.0]); a = a[:3] / a[3]
        b = inv @ np.array([nx, ny, 1.0, 1.0]); b = b[:3] / b[3]
        d = b - a; d /= np.linalg.norm(d)
        return self.posicion(), d
    def ejes_en_pantalla(self):
        """[(nombre, color, derecha, arriba, hacia_el_observador)] de los ejes X, Y, Z del mundo vistos desde la camara."""
        V = self.vista()[:3, :3]
        res = []
        for nombre, col, e in (('X', (0.95, 0.30, 0.30), (1, 0, 0)), ('Y', (0.30, 0.85, 0.30), (0, 1, 0)),
                               ('Z', (0.40, 0.55, 1.00), (0, 0, 1))):
            v = V @ np.array(e, dtype=float)
            res.append((nombre, col, float(v[0]), float(v[1]), float(v[2])))
        return res
    def orbitar(self, dx, dy):
        self.yaw -= dx * 0.5
        self.pitch = max(-89.0, min(89.0, self.pitch + dy * 0.5))
    def acercar(self, pasos):
        self.distancia = max(2.0, min(60.0, self.distancia * (0.9 ** pasos)))

def rayo_caja(origen, direccion, cmin, cmax):
    """Distancia t a la que el rayo entra en la caja alineada con los ejes, o None."""
    t0, t1 = 0.0, 1e9
    for i in range(3):
        if abs(direccion[i]) < 1e-12:
            if origen[i] < cmin[i] or origen[i] > cmax[i]:
                return None
        else:
            a = (cmin[i] - origen[i]) / direccion[i]; b = (cmax[i] - origen[i]) / direccion[i]
            if a > b: a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                return None
    return t0

def rayo_anillo(origen, direccion, centro, normal, radio, tol):
    """Distancia t a la que el rayo atraviesa la corona circular (anillo) de radio `radio` +- `tol`, centrada en `centro` y
    contenida en el plano de normal `normal`, o None. Se usa para las flechas circulares de los vertices: solo responde donde
    se dibuja el arco, no en el hueco del centro (que puede quedar delante de la pieza si se mira en diagonal)."""
    den = sum(direccion[i] * normal[i] for i in range(3))
    if abs(den) < 1e-9:
        return None
    t = sum((centro[i] - origen[i]) * normal[i] for i in range(3)) / den
    if t <= 0:
        return None
    d = math.sqrt(sum((origen[i] + t * direccion[i] - centro[i]) ** 2 for i in range(3)))
    return t if abs(d - radio) <= tol else None

def a_gl(M):
    """Matriz 4x4 (filas) -> 16 floats en orden de columnas para OpenGL."""
    return np.ascontiguousarray(M.T, dtype=np.float32)
