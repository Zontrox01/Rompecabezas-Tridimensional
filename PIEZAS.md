# Las 27 piezas

En el juego las piezas se llaman, de la 01 a la 27: 01.Esquina.01 a 08.Esquina.08, 09.Arista.01 a 20.Arista.12, 21.Cara.01 a 26.Cara.06 y 27.Centro.01.
El número de la izquierda es el que se serigrafía en las caras al mostrar la solución. La columna "Pieza interna" es el identificador de `piezas.json`.

Cada pieza tiene seis caras, c1 a c6 = Arriba, Abajo, Izquierda, Derecha, Delante y Detrás, según el despliegue en cruz
(fila Izquierda-Delante-Derecha-Detrás, Arriba sobre Delante y Abajo bajo Delante). El punto (·) es una cara lisa.
Código interno: A y C llevan dos tetones en una diagonal (A de arriba-izquierda a abajo-derecha, C de arriba-derecha a abajo-izquierda);
T y G llevan dos agujeros. Se unen A con T y C con G.

| Nombre en el juego | Pieza interna | c1 Arriba | c2 Abajo | c3 Izquierda | c4 Derecha | c5 Delante | c6 Detrás |
|---|---|---|---|---|---|---|---|
| 01.Esquina.01 | P20 | T | · | · | C | G | · |
| 02.Esquina.02 | P21 | G | · | · | G | A | · |
| 03.Esquina.03 | P22 | T | · | · | A | T | · |
| 04.Esquina.04 | P23 | A | · | · | G | C | · |
| 05.Esquina.05 | P24 | G | · | · | G | C | · |
| 06.Esquina.06 | P25 | T | · | · | C | A | · |
| 07.Esquina.07 | P26 | T | · | · | A | A | · |
| 08.Esquina.08 | P27 | C | · | · | A | G | · |
| 09.Arista.01 | P08 | T | · | · | C | T | T |
| 10.Arista.02 | P09 | G | · | · | A | T | A |
| 11.Arista.03 | P10 | C | · | · | T | A | C |
| 12.Arista.04 | P11 | A | · | · | G | C | G |
| 13.Arista.05 | P12 | T | · | · | A | T | G |
| 14.Arista.06 | P13 | T | · | · | T | C | G |
| 15.Arista.07 | P14 | G | · | · | C | A | A |
| 16.Arista.08 | P15 | C | · | · | G | G | C |
| 17.Arista.09 | P16 | G | · | · | G | G | C |
| 18.Arista.10 | P17 | T | · | · | C | C | C |
| 19.Arista.11 | P18 | C | · | · | G | G | A |
| 20.Arista.12 | P19 | C | · | · | T | G | T |
| 21.Cara.01 | P02 | G | · | C | C | T | A |
| 22.Cara.02 | P03 | C | · | T | A | T | T |
| 23.Cara.03 | P04 | T | · | T | G | C | C |
| 24.Cara.04 | P05 | G | · | C | G | C | T |
| 25.Cara.05 | P06 | C | · | G | G | A | C |
| 26.Cara.06 | P07 | G | · | A | C | A | A |
| 27.Centro.01 | P01 | C | T | A | A | A | G |

## Piezas que usa cada figura

| Figura | Cubos | Piezas que se usan (números) |
|---|---|---|
| 2x2x2 | 8 | 01, 02, 03, 04, 05, 06, 07, 08 |
| 2x2x3 | 12 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 12, 15, 16 |
| 2x3x3 | 18 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 14, 15, 16, 20, 21, 25 |
| 3x3x3 | 27 | las 27 |

## Cómo se ha comprobado

Con un buscador independiente que prueba todas las formas posibles de montar cada figura con las 27 piezas (en las 24 orientaciones):

- 2x2x2, 2x2x3, 2x3x3 y 3x3x3: una única solución en cada una, salvo girar la figura entera.
- Las 27 piezas son distintas entre sí, con 1 centro, 6 de cara, 12 de arista y 8 de esquina.
- Variación entre niveles: al comparar dos niveles cualesquiera, como máximo la mitad de las piezas de un mismo tipo (esquinas, aristas o caras)
  conservan la misma posición relativa y orientación, aunque se gire la figura entera. En las soluciones de referencia que muestra el juego,
  solo una pieza (de 8 esquinas) ocupa la misma esquina en dos niveles, y con distinta orientación.
