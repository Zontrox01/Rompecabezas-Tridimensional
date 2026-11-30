"""Textos de las ayudas contextuales (etiquetas que salen tras 3 s con el raton quieto). Logica pura, sin Qt."""

EJES = ('X', 'Y', 'Z')
COLORES = ('rojo', 'verde', 'azul')

SOLUCION = ('Solución del nivel: cada cubo en su posición y orientación correctas, separado una celda de los demás.<br>'
            'Arrastra para girar la vista y usa la rueda para acercar. El subrayado de cada número indica cuál es el derecho.')
PASAR = 'Saca la pieza seleccionada al tablero, separada del bloque, para girarla y colocarla.'
BANDEJA = 'Elige una pieza: aparecerá en la ventana «Pieza seleccionada».'

def _sentido(d):
    return '%s%s' % ('+' if sum(d) > 0 else '-', EJES[[i for i in range(3) if d[i]][0]])

def texto_pieza(obj, sel):
    """Ayuda de la ventana «Pieza seleccionada» segun la zona caliente bajo el raton (obj) o la zona general (None)."""
    if not sel:
        return 'Elige una pieza en la bandeja para verla aquí.'
    if obj and obj[0] == 'flecha':
        e = obj[1]
        return ('Clic: gira la pieza 90º alrededor del eje %s (%s), hacia donde se mueve esta cara.<br>'
                'La zona no se dibuja; es la misma que la de las flechas de giro del tablero.' % (EJES[e], COLORES[e]))
    if obj and obj[0] == 'vertice':
        return ('Clic: gira la pieza sobre este vértice, en el sentido de las agujas del reloj visto desde el vértice<br>'
                '(equivale a dos giros de 90º seguidos). La zona no se dibuja.')
    return ('Arrastra con el ratón para mirar la pieza desde cualquier lado (360º) y usa la rueda para acercar.<br>'
            'Para girarla, haz clic en una cara hacia el lado al que quieres moverla, o junto a un vértice (las zonas no se dibujan).')

def texto_tablero(obj, sel, flotante, puede_mover=None):
    """Ayuda del tablero segun lo que hay bajo el raton (obj) o la ayuda general (None)."""
    t = obj[0] if obj else None
    if t == 'giro_bloque':
        e = obj[1]
        txt = ('Gira 90º, en el sentido de las agujas del reloj, todo el bloque de piezas colocadas alrededor del eje %s (%s).<br>'
               'Las uniones se conservan.' % (EJES[e], COLORES[e]))
        return txt if obj[2] else txt + ' Se activa cuando hay piezas colocadas.'
    if t == 'flecha':
        e = obj[1]
        return 'Gira la pieza 90º alrededor del eje %s (%s), hacia donde apunta la flecha.' % (EJES[e], COLORES[e])
    if t == 'mover':
        d = obj[1]
        txt = 'Desplaza la pieza una celda en el sentido %s.' % _sentido(d)
        return txt if puede_mover in (None, True) else txt + '<br>En esa dirección no se puede mover más (borde del tablero o celda ocupada).'
    if t == 'vertice':
        return ('Gira la pieza sobre este vértice, en el sentido de las agujas del reloj visto desde el vértice<br>'
                '(equivale a dos giros de 90º seguidos).')
    if t == 'flotante':
        return ('Pieza lista para colocar. <b>Intro</b>: encajarla donde está, si encaja. '
                '<b>Esc</b> o clic derecho: devolverla a la bandeja.')
    if t == 'pieza':
        return 'Clic derecho: quitar esta pieza del tablero y devolverla a la bandeja.'
    if t == 'fantasma':
        return ('Celda donde la pieza encaja con esta orientación: <b>clic</b> para colocarla.' if obj[2]
                else 'Aquí la pieza no encaja con la orientación actual.')
    if not sel:
        return 'Elige una pieza en la bandeja y pulsa «Pasar pieza al tablero».<br>Arrastra para girar la vista y usa la rueda para acercar.'
    if flotante is None:
        return 'Pulsa «Pasar pieza al tablero» para sacar la pieza al tablero.<br>Arrastra para girar la vista y usa la rueda para acercar.'
    return ('Gira la pieza con las flechas de sus caras y desplázala con las flechas de colores (o con A/D, Q/E, W/S).<br>'
            'Colócala con <b>Intro</b> o con un clic en una celda verde. Esc o clic derecho: devolverla a la bandeja.')


# ---------------------------------------------------------------- disenador de piezas para impresion 3D
PLANTA = ('Las seis caras de la pieza 21.Cara.01 vistas de frente, en el despliegue en cruz, siempre en alambre.<br>'
          'Cada cara muestra sus tetones o agujeros con su diámetro; en una de ellas se acota la separación al centro.')
DETALLE = ('Ampliación del encaje de un tetón en un agujero (corte por el eje), siempre en alambre.<br>'
           'Muestra los diámetros, la holgura, el largo del tetón, la profundidad del agujero y lo que sobra al fondo.')
OPCIONES = 'Medidas de las piezas. Se aplican a las 27 piezas; aquí se ve la 21.Cara.01. Los cambios se ven al instante en las tres vistas.'

def texto_diseno_3d(obj):
    """Ayuda de la «Vista 3D de la pieza» del disenador, segun la zona caliente bajo el raton."""
    if obj and obj[0] in ('flecha', 'vertice'):
        return texto_pieza(obj, True)
    return ('Pieza 21.Cara.01 con las medidas actuales. Arrastra con el ratón para mirarla desde cualquier lado (360º) y usa la rueda para acercar.<br>'
            'Para girarla, haz clic en una cara hacia el lado al que quieres moverla, o junto a un vértice (las zonas no se dibujan).<br>'
            'F2 cambia entre sólido y wireframe.')
