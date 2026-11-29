"""Geometria de los numeros serigrafiados en las caras (sin OpenGL, comprobable sin pantalla).

Cada numero se forma con segmentos de siete segmentos y lleva un subrayado debajo, para saber si se lee al derecho o al revés
(por ejemplo 06 y 90 son iguales al girarlos 180 grados, pero con el subrayado no).
Coordenadas en la cara: x hacia la derecha, y hacia arriba, con el origen en el centro de la cara (cubo de lado 1)."""

ANCHO, ALTO, GROSOR = 0.10, 0.19, 0.024      # de cada digito
SEPARACION = 0.15                              # entre centros de digitos
SUBRAYADO_GAP, SUBRAYADO_GROSOR = 0.030, 0.022

_SEG = {'a': (-ANCHO / 2, ALTO / 2 - GROSOR, ANCHO / 2, ALTO / 2),
        'g': (-ANCHO / 2, -GROSOR / 2, ANCHO / 2, GROSOR / 2),
        'd': (-ANCHO / 2, -ALTO / 2, ANCHO / 2, -ALTO / 2 + GROSOR),
        'f': (-ANCHO / 2, 0, -ANCHO / 2 + GROSOR, ALTO / 2),
        'b': (ANCHO / 2 - GROSOR, 0, ANCHO / 2, ALTO / 2),
        'e': (-ANCHO / 2, -ALTO / 2, -ANCHO / 2 + GROSOR, 0),
        'c': (ANCHO / 2 - GROSOR, -ALTO / 2, ANCHO / 2, 0)}
_DIG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd',
        '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}

def rectangulos(texto, subrayado=True):
    """Rectangulos (x0, y0, x1, y1) del numero, centrados en la cara, con el subrayado debajo."""
    out = []
    for k, ch in enumerate(texto):
        cx = (k - (len(texto) - 1) / 2.0) * SEPARACION
        for sg in _DIG[ch]:
            x0, y0, x1, y1 = _SEG[sg]
            out.append((cx + x0, y0, cx + x1, y1))
    if subrayado:
        mitad = (len(texto) - 1) * SEPARACION / 2.0 + ANCHO / 2 + 0.012
        y1 = -ALTO / 2 - SUBRAYADO_GAP
        out.append((-mitad, y1 - SUBRAYADO_GROSOR, mitad, y1))
    return out
