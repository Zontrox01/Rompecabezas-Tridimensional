# Guía para imprimir las piezas en 3D

Esta guía está pensada para quien nunca ha usado una impresora 3D. Resume los pasos y los archivos que necesitas.

> **Nota:** desde el juego puedes abrir **Archivo › Diseño impresión 3D** (`Ctrl`+`D`): un diseñador gráfico donde cambias las medidas de las piezas, ves el resultado al instante y generas los archivos STL eligiendo la carpeta, sin usar la línea de comandos. Tiene su propia guía.

## 1. Qué archivos necesitas

Cada pieza es un archivo **STL**, el formato estándar que entienden todos los programas de impresión 3D. Un STL describe la forma
de la pieza con triángulos y sus medidas están en **milímetros**.

La carpeta `stl/` tiene 29 archivos:

| Archivos | Qué son |
|---|---|
| `01_Esquina_01.stl` ... `08_Esquina_08.stl` | las 8 esquinas |
| `09_Arista_01.stl` ... `20_Arista_12.stl` | las 12 aristas |
| `21_Cara_01.stl` ... `26_Cara_06.stl` | las 6 caras |
| `27_Centro_01.stl` | el centro |
| `prueba_ajuste_tetones.stl` y `prueba_ajuste_agujeros.stl` | dos bloques pequeños para probar el ajuste **antes** de imprimir las 27 piezas |

Los nombres son los mismos que ves en el juego. Cada pieza ya viene **orientada para imprimir**: una cara lisa (o con agujeros)
apoyada en la cama, de modo que **no hay que girarla** en el programa. Los tetones quedan hacia arriba o de lado, nunca hacia la cama.

Medidas por defecto (se pueden cambiar, ver el apartado 6): cubo de **30 mm** de lado; tetones de 5,4 mm de diámetro y 3 mm de largo;
agujeros de 5,8 mm de diámetro y 3,4 mm de profundidad. El tetón entra en el agujero con 0,2 mm de holgura por cada lado. Con estas medidas
un cubo mide 30 mm y los tetones sobresalen 3 mm, así que cada pieza cabe en una cama de 40 x 40 mm; el 3x3x3 montado mide 90 mm.

### ¿Macizas o huecas?

Los modelos son **macizos**: no tienen ninguna cavidad interior (cada pieza es una malla cerrada con el volumen de un cubo de 30 mm,
unos 27 000 mm³, menos lo que quitan los agujeros). Lo que hay dentro de la pieza impresa lo decide el laminador con el ajuste de **relleno**:

- Con un 15 % o 20 % el interior queda como una rejilla (no es un hueco vacío) rodeada de paredes sólidas. Es lo recomendado y lo que
  suponen las estimaciones de tiempo y material de esta guía.
- Con un 100 % la pieza sale totalmente maciza: pesa más, tarda más y gasta más filamento. Solo compensa si las piezas van a recibir mucho trato.
- Los tetones miden 5,4 mm de diámetro, así que con 3 paredes ya salen prácticamente macizos con cualquier relleno.

## 2. Qué necesitas

- Una impresora 3D de filamento (tipo FDM, la más habitual). Cualquier modelo con cama de 100 x 100 mm o más sirve.
- Filamento **PLA** (el más fácil de imprimir). Se puede usar un color por tipo de pieza (por ejemplo naranja las esquinas, verde las aristas,
  azul las caras y gris el centro), como en el juego, o un solo color.
- Un programa **laminador** (en inglés *slicer*), gratuito, que convierte el STL en las instrucciones que entiende la impresora (un archivo
  *G-code*). Los más usados son **UltiMaker Cura**, **PrusaSlicer**, **OrcaSlicer** y **Bambu Studio** (para impresoras Bambu). Si tu impresora
  tiene un programa propio, úsalo.

## 3. Pasos

1. **Instala el laminador** y elige en él tu modelo de impresora (la primera vez te lo pregunta). Así conoce el tamaño de tu cama.
2. **Abre un STL**: arrástralo a la ventana. No lo gires ni lo muevas de forma que cambie su orientación; solo puedes colocarlo en otro sitio
   de la cama.
3. **Ajustes recomendados** (los nombres cambian un poco según el programa):

   | Ajuste | Valor |
   |---|---|
   | Material | PLA (la temperatura la indica el carrete) |
   | Altura de capa | 0,2 mm |
   | Paredes (perímetros) | 3 (unos 1,2 mm) |
   | Relleno | 15 % a 20 % |
   | Soportes | desactivados |
   | Adherencia a la cama | falda (*skirt*) o ninguna; borde (*brim*) solo si tu cama lo necesita |

4. **Lamina** (botón *Slice* o *Laminar*) y mira la **vista previa** por capas. Comprueba que los tetones que salen de lado, que se imprimen como
   cilindros tumbados, se ven completos. Con PLA suelen salir bien.
5. **Guarda el G-code** en la tarjeta SD o el USB de tu impresora, o envíalo por Wi-Fi si tu modelo lo permite, y empieza la impresión.
6. **Limpia la pieza**: quita los hilitos de plástico y repasa los agujeros. Una broca de 6 mm girada a mano o una lima pequeña ayudan si algún
   agujero ha quedado estrecho.

## 4. Primero, la prueba de ajuste

Antes de imprimir las 27 piezas, imprime `prueba_ajuste_tetones.stl` y `prueba_ajuste_agujeros.stl` (son bloques pequeños de entre media hora y una hora
cada uno, según la impresora). Cada impresora y cada filamento dan medidas ligeramente distintas.

- El bloque con tetones debe entrar en el de agujeros **empujando suave con la mano**, y quedar firme sin forzar.
- Si queda **muy apretado**: aumenta la holgura a 0,3 mm.
- Si queda **suelto**: baja la holgura a 0,1 mm.

Para regenerar los archivos con otra holgura (hace falta Python instalado, nada más) abre una terminal en la carpeta del proyecto y ejecuta:

```
python generar_stl.py --holgura 0.3 --salida stl_holgura_03
```

Se crea una carpeta nueva con los 29 archivos. Repite la prueba hasta que el ajuste sea bueno y entonces imprime todas las piezas.

## 5. Tiempo y material (orientativo)

Con las medidas por defecto, cada pieza consume unos 12 a 16 g de PLA y tarda de 1 a 2 horas según la velocidad de la impresora. Las 27 piezas
rondan los 400 g de filamento (menos de medio carrete) y entre 30 y 50 horas de impresión. Son cifras aproximadas: tu laminador te da el dato
exacto de cada pieza al laminar.

## 6. Cambiar las medidas

```
python generar_stl.py --lado 35                  # cubos de 35 mm
python generar_stl.py --lado 25 --radio-teton 2.2 --largo-teton 2.4   # cubos de 25 mm con tetones más pequeños
python generar_stl.py --holgura 0.25 --salida mis_stl
```

El programa avisa si las medidas elegidas no son razonables. Con los tetones por defecto el lado no debería bajar de unos 30 mm, porque
entre los agujeros de caras contiguas tiene que quedar una pared de al menos 1 mm. Para cubos más pequeños reduce también el tamaño de
los tetones, como en el segundo ejemplo.

## 7. Si no tienes impresora

Muchos servicios de impresión 3D (locales o por internet) aceptan archivos STL. Pídeles PLA o PETG, capa de 0,2 mm, sin soportes y que
**respeten la orientación del archivo**. Imprime primero los dos bloques de prueba para comprobar el ajuste.

## 8. Cómo reconocer las piezas ya impresas

Las 27 piezas se parecen mucho. Como hay que distinguirlas, marca el número de cada una con un rotulador permanente en una cara lisa.
La pieza 27 (centro) no tiene ninguna cara lisa: márcala en el borde. Los números son los que muestra el juego en el modo solución.

## 9. Qué se ha comprobado y qué no

Los archivos se han generado y comprobado por programa: las 27 mallas están cerradas (sin agujeros en la superficie), su volumen coincide con
el calculado, los tetones y agujeros de una misma pieza no se tocan, y en la solución de cada nivel el eje de cada tetón coincide con el eje
del agujero de la pieza vecina. **No se han probado en un laminador ni en una impresora real**, por lo que conviene hacer la prueba de ajuste del
apartado 4 y mirar la vista previa antes de imprimir todo. Si tu laminador avisa de errores en la malla, indícalo.

## Glosario

- **FDM**: impresión con filamento de plástico fundido, capa a capa.
- **Laminador (slicer)**: programa que convierte el STL en las instrucciones de impresión.
- **G-code**: archivo con las instrucciones que lee la impresora.
- **Soportes**: estructuras de apoyo para partes en voladizo. Aquí no se necesitan.
- **Relleno**: cuánto plástico lleva el interior de la pieza; un 15 % a 20 % es suficiente.
- **Falda (skirt) y borde (brim)**: línea o ala de plástico alrededor de la pieza para limpiar la boquilla o agarrar mejor a la cama.
