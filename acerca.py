"""Datos del cuadro «Acerca de…» (sin Qt, para poder comprobarlos sin pantalla)."""

NOMBRE = 'Rompecabezas Tridimensional'
VERSION = '1.0'
AUTOR = 'Luis Miguel Ramos'
ENLACE = 'https://github.com/Zontrox01'

def html():
    """Texto del cuadro: nombre, version y autor, con el nombre del autor como enlace."""
    return ('<h3>%s</h3><p>Versión %s</p><p>Desarrollado por: <a href="%s">%s</a></p>'
            % (NOMBRE, VERSION, ENLACE, AUTOR))
