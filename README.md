# Rompecabezas Tridimensional

Rompecabezas 3D en Python + PySide6 + OpenGL. Hay 27 cubos que se unen entre sí con tetones y agujeros y
con ellos se forman cuatro figuras, de menor a mayor dificultad:

| Nivel | Figura | Cubos |
|---|---|---|
| 1 | 2x2x2 | 8 |
| 2 | 2x2x3 | 12 |
| 3 | 2x3x3 | 18 |
| 4 | 3x3x3 | 27 |

## Guía del jugador

`ayuda.html` es una guía pensada solo para quien juega, sin nada de instalación ni programación: explica qué es el juego, las piezas, los niveles,
la pantalla, una primera partida paso a paso, cómo girar y colocar piezas, las opciones del menú, la solución, las partidas guardadas, los atajos,
consejos y preguntas frecuentes, con ilustraciones. Es una sola página web que funciona sin conexión y se abre desde el menú **Ayuda › Ayuda**
(también se puede abrir directamente con el navegador). Las ilustraciones son esquemas, no capturas de pantalla.

## Cómo se ejecuta

```
pip install -r requirements.txt
python main.py
```

Las pruebas de la lógica no necesitan pantalla ni PySide6:

```
python test_modelo.py
python test_partida.py
python test_camara.py
python test_flotante.py
python test_numeros.py
python test_stl.py
python test_seleccion.py
python test_giros.py
python test_ayudas.py
python test_ayuda_html.py
python test_diseno.py
python test_interfaz_diseno.py
python test_interfaz.py
```

## Reglas del juego

- Las 27 piezas son siempre las mismas (están en `piezas.json`), como en un juego físico. No se generan al arrancar.
- Cada cara es lisa o tiene dos tetones o dos agujeros colocados en una de las dos diagonales de la cara.
  Dos caras enfrentadas se unen si una tiene tetones y la otra agujeros y las diagonales coinciden en la posición de encaje.
  Como las piezas se giran, el juego solo deja colocar una pieza si encaja de verdad con **todas** las piezas vecinas.
- Nota técnica: internamente (`piezas.json`, `PIEZAS.md`, `modelo.py`) las caras se codifican con las letras A y C (tetones en una u
  otra diagonal) y T y G (agujeros), con el despliegue en cruz fila Izquierda-Delante-Derecha-Detrás, Arriba sobre Delante y Abajo
  bajo Delante; se unen A con T y C con G. El jugador no ve esas letras en pantalla.
- Las caras exteriores de la figura final son lisas.
- Hay 4 tipos de pieza: 1 centro (ninguna cara lisa), 6 de cara (una lisa), 12 de arista (dos lisas) y 8 de esquina (tres lisas).

## Controles

### Barra de menú

| Menú | Opción | Atajo |
|---|---|---|
| Archivo | Cargar sesión | Ctrl+O |
| | Guardar sesión | Ctrl+S |
| | Diseño impresión 3D: abre el diseñador de piezas (ver «Impresión 3D») | Ctrl+D |
| | Salir | Ctrl+Q |
| Preferencias | Nivel de dificultad: 2x2x2 (8 piezas), 2x2x3 (12 piezas), 2x3x3 (18 piezas), 3x3x3 (27 piezas) | Ctrl+1, Ctrl+2, Ctrl+3, Ctrl+4 |
| | Reiniciar nivel | Ctrl+R |
| | Mostrar Sólido / Mostrar Wireframe | F2 |
| | Mostrar / Ocultar piezas sobrantes | F3 |
| | Mostrar / Ocultar celdas colindantes | F4 |
| | Mostrar / Ocultar rotación desde vértices | F6 |
| | Mostrar / Ocultar ayudas | F1 |
| | Mostrar / Ocultar solución | F5 |
| Ayuda | Ayuda: abre la guía del jugador (`ayuda.html`) en el navegador | Mayús+F1 |
| | Acerca de…: versión 1.0 y autor (con enlace a su perfil) | Ctrl+F1 |

- **Sólido / Wireframe**: cambia el dibujo de las piezas, tanto de la pieza seleccionada como de las del tablero. En wireframe las aristas
  conservan el color del tipo de pieza. Las flechas de giro y de desplazamiento siguen siempre sólidas.
- **Piezas sobrantes**: oculta de la bandeja las piezas que no se usan en el nivel (en el nivel 3x3x3 no hay ninguna sobrante).
- **Celdas colindantes**: muestra también, en rojo, las celdas vecinas del bloque donde la pieza no encaja. Las verdes, donde sí encaja, se ven siempre.
- **Rotación desde vértices**: muestra, en el tablero, unas flechas circulares doradas en los vértices de la pieza flotante que miran hacia ti.
  Cada una gira la pieza 120º sobre ese vértice, en el sentido de las agujas del reloj visto desde el vértice (equivale a dos giros de 90º seguidos;
  desde el vértice +x+y+z, X −90º y después Y −90º). Es opcional y está oculta al empezar.
- **Ayudas**: con ellas activadas, si el ratón se queda quieto más de 3 segundos aparece una etiqueta **contextual**, según lo que haya bajo el cursor:
  los iconos de giro del bloque, una flecha de giro, una flecha de desplazamiento, una flecha de vértice, la pieza flotante (explica Intro y Esc),
  una celda verde, una pieza colocada o la zona vacía; y en la ventana *Pieza seleccionada*, las zonas calientes o el resto. Están activadas al empezar.
  El botón *Pasar pieza al tablero* y la bandeja tienen además su propia etiqueta.
- **Solución**: muestra en el tablero los cubos del nivel seleccionado en su posición y orientación correctas, separados una celda unos de otros
  y con su número serigrafiado en el centro de cada cara. Cada número lleva un subrayado debajo, para saber si se lee al derecho o al revés.
  Se puede girar la vista y acercar. Mientras se muestra, la colocación está desactivada; al ocultarla se vuelve al tablero propio, que no se ha tocado.

### Pantalla

- **Bandeja** (izquierda): las piezas están ordenadas en esquinas, aristas, caras y centro, y se llaman de 01.Esquina.01 a 27.Centro.01
  (la tabla está en `PIEZAS.md`). Elige una pieza.
- **Panel central**: la ventana *Pieza seleccionada* y el botón **Pasar pieza al tablero**, que saca la pieza al tablero sin colocar, separada del
  bloque ya montado y con los mismos ejes que el tablero. Aparece con un marco: amarillo si está lejos del bloque, verde si encaja donde está y rojo
  si toca el bloque pero no encaja. No hay más botones: todo lo demás se hace con el ratón y el teclado.
  - **Mirar la pieza**: arrastra con el ratón para verla desde cualquier lado (360º) y usa la rueda para acercar.
  - **Girar la pieza** (zonas calientes sin dibujar): haz clic en una cara hacia el lado al que quieres moverla (cuatro zonas por cara, el mismo giro de 90º
    que las flechas de las caras del tablero) o junto a un vértice (giro de 120º sobre ese vértice, en el sentido de las agujas del reloj). El cursor
    cambia a una mano sobre estas zonas.
  - **Teclado**: A/D mueven la pieza flotante en X, Q/E en Y y W/S en Z (una celda cada vez); **Intro** la encaja; **Esc** la devuelve a la bandeja.
- **Ejes de coordenadas** (esquina superior derecha de la pieza y del tablero): X rojo, Y verde y Z azul, con los mismos colores en las dos
  vistas, en los botones de giro y de mover y en las flechas.
- **Tablero** (derecha): arrastra para girar la vista y usa la rueda para acercar.
  - **Flechas de giro**: sobre las caras de la pieza flotante que miran hacia ti aparecen flechas que indican hacia dónde se mueve
    esa cara al girar 90º. Haz clic en una flecha para girar la pieza. Su color es el del eje de giro.
  - **Flechas circulares de vértice** (opcionales, menú Preferencias): giran la pieza flotante sobre un vértice, en sentido horario.
  - **Flechas de desplazamiento**: seis flechas de colores rodean la pieza flotante, una por cada sentido de cada eje y junto a la cara
    correspondiente. Un clic en una desplaza la pieza una celda en ese sentido; está en gris si en esa dirección no se puede mover
    (borde del tablero o celda ocupada).
  - **La pieza solo se coloca** con un clic en una celda verde o con la tecla Intro. Al moverla por una celda verde no se coloca
    sola, y pulsar una flecha cuya celda vecina es verde mueve la pieza, no la coloca.
  - **Giro del bloque**: arriba a la izquierda hay tres flechas circulares en el sentido de las agujas del reloj (X rojo, Y verde, Z azul). Cada una gira 90º, todas juntas, las piezas
    ya colocadas alrededor de ese eje, visto desde su lado positivo, para poder trabajar por otro lado del bloque. Las uniones y la figura completa se conservan; cuatro giros
    seguidos lo dejan como estaba. Solo responden si hay piezas colocadas y no con la solución a la vista. La pieza flotante no gira; si el giro
    la dejara dentro del bloque, se aparta.
  - Clic derecho en una pieza colocada: la devuelve a la bandeja con su orientación (también con otra pieza seleccionada).
  - Clic derecho en un espacio vacío, o Esc: deselecciona la pieza.
- La primera pieza se coloca en la celda central; las siguientes, pegadas a las ya puestas.
- Al formar la figura con todas las caras exteriores lisas, el juego lo avisa.

## Impresión 3D

Hay dos formas de generar los archivos STL para fabricar las piezas con una impresora 3D (un archivo por pieza, 27, y dos bloques pequeños de prueba de ajuste,
con las medidas en milímetros y cada pieza ya orientada para imprimir).

### Con el diseñador (recomendado): Archivo › Diseño impresión 3D (Ctrl+D)

Abre una ventana aparte, con su propia guía (`ayuda_diseno.html`, desde su menú Ayuda), con cuatro zonas:

| Zona | Qué hay |
|---|---|
| Barra de menús | **Archivo**: Guardar configuración (Ctrl+S), Cargar configuración (Ctrl+O), Generar archivos STL (Ctrl+G, eligiendo la carpeta de destino) y Volver al juego (Ctrl+W). **Preferencias**: Mostrar Wireframe / Mostrar Sólido (F2). **Ayuda**: Ayuda (Mayús+F1) y Acerca de… (Ctrl+F1) |
| Opciones de diseño (izquierda) | Lado del cubo, separación al centro de la cara (automática o fija), radio y largo del tetón, holgura, profundidad extra del agujero y segmentos de los círculos, con las medidas derivadas, avisos y errores |
| Vista 3D de la pieza (centro) | La pieza con las medidas reales, con las mismas opciones que «Pieza seleccionada» del juego (girar la vista, zoom, zonas calientes de caras y vértices, etiquetas de ayuda) y sólido o wireframe |
| Vista de las piezas y detalle (derecha) | Siempre en wireframe: las seis caras en planta y un detalle ampliado del encaje de un tetón con un agujero |

Todo el diseño se hace sobre la pieza **21.Cara.01**; las medidas valen para las 27 piezas. Los errores (por ejemplo, agujeros que se cortan entre sí) impiden generar los archivos;
los avisos solo piden confirmación. La última configuración se recuerda sola. Con medidas por defecto salen los mismos archivos que con la línea de comandos.

### Con la línea de comandos

```
python generar_stl.py                       # medidas por defecto: cubo de 30 mm, carpeta stl/
python generar_stl.py --holgura 0.3         # otra holgura entre tetones y agujeros
```

Los pasos, los ajustes del laminador y la prueba de ajuste están explicados para principiantes en `GUIA_IMPRESION_3D.md` y, desde el diseñador, en `ayuda_diseno.html`.
Los archivos ya generados con las medidas por defecto van en la carpeta `stl/` del segundo zip.

## Sesiones

La partida se guarda sola al cerrar y en cada movimiento (`~/.rompecabezas_cubos/sesion.json`) y se recupera al abrir. Con **Archivo > Guardar sesión**
y **Archivo > Cargar sesión** se manejan otros archivos. Cada nivel conserva su propio tablero. También se guardan las opciones de vista
(wireframe, celdas colindantes, ayudas y piezas sobrantes).

## Las piezas

El juego de piezas (`piezas.json`, tabla completa en `PIEZAS.md`) se calculó por ordenador y se verificó con un buscador independiente
que prueba todos los montajes posibles de cada figura:

| Figura | Montajes distintos (salvo girar la figura entera) |
|---|---|
| 2x2x2 | 1 |
| 2x2x3 | 1 |
| 2x3x3 | 1 |
| 3x3x3 | 1 |

Las 27 piezas son distintas entre sí. Además, entre dos niveles cualesquiera, como máximo la mitad de las piezas de un mismo tipo
(esquinas, aristas o caras) conserva la misma posición relativa y orientación, aunque se gire la figura entera.
Para cambiar de juego de piezas basta con sustituir `piezas.json`; el programa no cambia.

## Formato de `piezas.json`

- `piezas`: lista de 27 con `id`, `tipo` y `caras` (`c1` Arriba, `c2` Abajo, `c3` Izquierda, `c4` Derecha, `c5` Delante, `c6` Detrás),
  cada una con `S` (lisa), `A`, `C` (tetones) o `T`, `G` (agujeros).
- `niveles`: para cada figura, sus medidas, las piezas que se usan y una solución de referencia (pieza, celda y orientación).
