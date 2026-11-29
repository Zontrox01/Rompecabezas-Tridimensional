"""Pruebas de la eleccion de objeto bajo el raton: python test_seleccion.py"""
from seleccion import elegir_objeto

F = ('mover', (1, 0, 0)); G = ('fantasma', (3, 3, 3), True); P = ('pieza', (2, 3, 3)); G2 = ('fantasma', (4, 3, 3), False)
# la flecha de desplazamiento queda dentro de la celda verde y el rayo la atraviesa despues: debe ganar la flecha
assert elegir_objeto([(5.2, F)], [], [(5.0, G)]) == F
# una pieza real delante de la flecha la tapa
assert elegir_objeto([(5.2, F)], [(4.0, P)], [(5.0, G)]) == P
# una pieza detras de la flecha no la tapa
assert elegir_objeto([(5.2, F)], [(6.0, P)], [(5.0, G)]) == F
# sin flechas gana lo mas cercano
assert elegir_objeto([], [(6.0, P)], [(5.0, G)]) == G
assert elegir_objeto([], [(4.0, P)], [(5.0, G)]) == P
assert elegir_objeto([], [], [(5.0, G2), (5.5, G)]) == G2
assert elegir_objeto([], [], []) is None
# entre varias flechas gana la mas cercana
assert elegir_objeto([(7.0, ('flecha', 0, 1)), (6.0, F)], [], []) == F
print('prioridad de las flechas sobre las celdas verdes: OK')
from seleccion import elegir_zona
cara = (10.0, ('flecha', 0, 1)); vert = (9.5, ('vertice', (1, 1, 1)))
assert elegir_zona([cara], [vert]) == cara                      # casi a la misma profundidad: gana la zona de la cara
assert elegir_zona([(10.15, ('mover', (0, 0, -1)))], [(8.19, ('vertice', (1, 1, 1)))])[1][0] == 'vertice'   # mucho mas lejos: gana el vertice
assert elegir_zona([], [vert]) == vert and elegir_zona([cara], []) == cara and elegir_zona([], []) is None
print('prioridad entre zonas de cara y de vertice: OK')
