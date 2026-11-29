"""Eleccion del objeto bajo el puntero del raton (logica pura, sin Qt ni OpenGL)."""

def elegir_objeto(flechas, otros, fantasmas):
    """Cada lista contiene tuplas (distancia, dato) de los objetos que atraviesa el rayo del raton.

    - flechas: flechas de giro y de desplazamiento de la pieza flotante.
    - otros: piezas del tablero y la pieza flotante.
    - fantasmas: celdas candidatas (verdes o rojas).

    Una flecha gana a las celdas fantasma aunque estas queden delante (la flecha de desplazamiento apunta a una celda vecina
    y el rayo atraviesa antes esa celda, de modo que al pulsar la flecha se colocaba la pieza sin querer). Solo una pieza real
    que quede delante puede tapar una flecha. Sin flechas, gana el objeto mas cercano."""
    a = min(flechas, key=lambda x: x[0]) if flechas else None
    otro = min(otros, key=lambda x: x[0]) if otros else None
    if a and (otro is None or a[0] < otro[0]):
        return a[1]
    f = min(fantasmas, key=lambda x: x[0]) if fantasmas else None
    cand = [x for x in (otro, f) if x]
    return min(cand, key=lambda x: x[0])[1] if cand else None


def elegir_zona(caras, vertices, margen=1.0):
    """Entre las zonas de rotacion de las caras (o flechas de desplazamiento) y las de los vertices, devuelve (distancia, dato) o None.

    Las cajas del raton de los vertices son grandes y suelen quedar por delante de las de las caras; por eso una zona de cara gana si
    esta a menos de `margen` (en unidades del cubo) por detras de la de vertice. Si esta mucho mas lejos, gana la de vertice."""
    c = min(caras, key=lambda x: x[0]) if caras else None
    v = min(vertices, key=lambda x: x[0]) if vertices else None
    if c and v:
        return c if c[0] <= v[0] + margen else v
    return c or v
