"""Pruebas de los textos de ayuda contextuales: python test_ayudas.py"""
import ayudas as a

# cada zona tiene su propia ayuda y la de los iconos de giro del bloque solo sale en esa zona
objs = [('giro_bloque', 0, True), ('flecha', 1, 1), ('mover', (1, 0, 0)), ('vertice', (1, 1, 1)), ('flotante', (3, 3, 3)),
        ('pieza', (3, 3, 3)), ('fantasma', (3, 3, 4), True), ('fantasma', (3, 3, 4), False), None]
textos = [a.texto_tablero(o, 'P01', (3, 3, 3), True) for o in objs]
assert all(t for t in textos) and len(set(textos)) == len(textos), 'cada zona debe tener un texto distinto'
assert 'bloque' in textos[0] and 'agujas del reloj' in textos[0] and 'bloque' not in ' '.join(textos[1:7])
assert 'eje X' in textos[0] and 'eje Y' in a.texto_tablero(('giro_bloque', 1, True), 'P01', None)
assert 'Se activa cuando hay piezas' in a.texto_tablero(('giro_bloque', 2, False), None, None)
assert '+X' in textos[2] and '-Z' in a.texto_tablero(('mover', (0, 0, -1)), 'P01', (3, 3, 3), True)
assert 'no se puede mover' in a.texto_tablero(('mover', (1, 0, 0)), 'P01', (3, 3, 3), False)
assert 'Intro' in textos[4] and 'Esc' in textos[4]                  # las funciones de los botones quitados: Encajar (Intro) y Deseleccionar (Esc)
assert 'clic' in textos[6] and 'no encaja' in textos[7]
# la ayuda general depende de la situacion
g = [a.texto_tablero(None, None, None), a.texto_tablero(None, 'P01', None), a.texto_tablero(None, 'P01', (3, 3, 3))]
assert len(set(g)) == 3 and 'Pasar pieza al tablero' in g[0] and 'Intro' in g[2]
# ventana de pieza
p = [a.texto_pieza(('flecha', 0, 1), 'P01'), a.texto_pieza(('vertice', (1, 1, 1)), 'P01'), a.texto_pieza(None, 'P01'), a.texto_pieza(None, None)]
assert all(p) and len(set(p)) == 4 and 'zonas no se dibujan' in p[2] and 'vértice' in p[1]
# ninguna ayuda menciona simbolos A, C, T, G
assert not any(' A ' in t or ' T ' in t for t in textos + g + p)
print('ayudas contextuales: un texto distinto por zona; los de los botones quitados (Intro, Esc) estan en la pieza flotante: OK')
