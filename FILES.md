# Archivos

| Archivo | Para qué sirve |
|---|---|
| `main.py` | Arranque del programa. |
| `ventana.py` | Ventana principal con la bandeja, el inspector de pieza y el tablero (PySide6). |
| `vista.py` | Widgets 3D con OpenGL: inspector de pieza y tablero, con giro, zoom y selección con el ratón. |
| `render.py` | Dibujo OpenGL de cubos, tetones, agujeros, celdas fantasma y suelo. |
| `camara.py` | Cámara orbital, proyección y rayo del ratón (numpy, sin OpenGL). |
| `flechas.py` | Geometría de las flechas de giro, de desplazamiento y de vértice de la pieza flotante, y la rotación desde vértices (sin OpenGL). |
| `numeros.py` | Geometría de los números serigrafiados en las caras, con su subrayado (sin OpenGL). |
| `generar_stl.py` | Genera los archivos STL de las 27 piezas y dos bloques de prueba para imprimirlos en 3D. |
| `GUIA_IMPRESION_3D.md` | Guía para principiantes: archivos, programa laminador, ajustes y prueba de ajuste. |
| `seleccion.py` | Qué objeto se elige bajo el ratón: las flechas ganan a las celdas verdes (sin Qt ni OpenGL). |
| `giros.py` | Zonas de los iconos de giro del bloque, arriba a la izquierda del tablero (sin Qt ni OpenGL). |
| `ayudas.py` | Textos de las ayudas contextuales (según la zona bajo el ratón), sin Qt. |
| `ayuda.html` | Guía del jugador (página web autocontenida con ilustraciones), que abre el menú Ayuda › Ayuda. |
| `acerca.py` | Datos del cuadro «Acerca de…»: nombre, versión 1.0 y autor con su enlace. |
| `ventana_diseno.py` | Ventana del diseñador de piezas para impresión 3D (opciones de diseño, vista 3D, planta y detalle). |
| `vista_diseno.py` | Vista 3D de la pieza del diseñador (reutiliza la de «Pieza seleccionada») y widget de los dibujos técnicos. |
| `diseno.py` | Lógica del diseñador sin Qt: medidas, validación, malla para la vista, configuración y generación de los STL. |
| `planos.py` | Dibujos técnicos en wireframe (seis caras en planta y detalle del encaje) sin Qt, convertibles a SVG. |
| `ayuda_diseno.html` | Guía del diseñador de piezas (página web autocontenida con ilustraciones). |
| `partida.py` | Estado de la partida: niveles, selección, orientación, ayuda, movimientos y sesión. |
| `modelo.py` | Reglas físicas: orientaciones, símbolos A/T/C/G, encaje y comprobación de la figura. |
| `resolver.py` | Buscador de soluciones para verificar los niveles. |
| `PIEZAS.md` | Tabla con las seis caras de cada pieza y las piezas que usa cada figura. |
| `piezas.json` | Las 27 piezas y los niveles. Es lo único que hay que cambiar para otro juego de piezas. |
| `test_modelo.py`, `test_partida.py`, `test_camara.py`, `test_flotante.py`, `test_numeros.py`, `test_stl.py`, `test_seleccion.py`, `test_giros.py`, `test_ayudas.py`, `test_ayuda_html.py`, `test_diseno.py`, `test_interfaz_diseno.py` |
| `simulacion_qt.py` | PySide6 y OpenGL simulados, compartidos por las pruebas de interfaz. |
| `test_interfaz.py` | Prueba de `ventana.py`, `vista.py` y `render.py` con PySide6 y OpenGL simulados (sin pantalla). | Pruebas sin pantalla. |
| `requirements.txt` | Dependencias. |
