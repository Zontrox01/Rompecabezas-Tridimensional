"""Iconos de giro del bloque, arriba a la izquierda del tablero (logica pura, sin Qt ni OpenGL)."""

LADO = 40                                                     # tamano de cada icono en pixeles
SEPARACION = 6
ZONAS = [(8 + i * (LADO + SEPARACION), 8, LADO, LADO) for i in range(3)]   # (x, y, ancho, alto) desde arriba a la izquierda; ejes X, Y, Z

def eje_en(x, y):
    """Eje (0=X, 1=Y, 2=Z) del icono que hay en el pixel (x, y) del tablero, o None."""
    for eje, (zx, zy, w, h) in enumerate(ZONAS):
        if zx <= x <= zx + w and zy <= y <= zy + h:
            return eje
    return None
