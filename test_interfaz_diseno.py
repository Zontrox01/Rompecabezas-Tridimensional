"""Prueba de la ventana del disenador de piezas (y de su acceso desde el juego) con PySide6 y OpenGL SIMULADOS:
python test_interfaz_diseno.py   (no sustituye a probar la ventana real, pero detecta muchos fallos antes de abrirla)"""
import json, math, os, re, sys, tempfile
import simulacion_qt as S
S.instalar()
from simulacion_qt import Aviso, Dialogo, Escritorio, Tooltip, Aplicacion, Punto
import numpy as np
import ventana, ventana_diseno
import diseno as D
from modelo import ROTS
from flechas import flechas_visibles, flechas_vertices, nueva_orientacion

tmp = tempfile.mkdtemp()
ventana.RUTA_SESION = os.path.join(tmp, 'sesion.json'); D.RUTA_CONFIG = os.path.join(tmp, 'diseno_auto.json')
VD = ventana_diseno.VentanaDiseno
VD.close = lambda self: self.closeEvent(None)                       # el cierre real de Qt llama a closeEvent
VD.show = lambda self: setattr(self, 'visible', True)

def pixel(cam, w, h, c):
    m = cam.proyeccion(w / h) @ cam.vista() @ np.array([*c, 1.0])
    return (m[0] / m[3] + 1) / 2 * w, (1 - m[1] / m[3]) / 2 * h

def nueva(juego=None):
    w = VD(juego); w.vista.width = lambda: 600; w.vista.height = lambda: 600
    w.vista.mapFromGlobal = lambda p: Punto(*p)
    return w

def menus_del_juego():
    """Juego pasa a llamarse Preferencias y Archivo gana «Diseño impresión 3D»."""
    fuente = open('ventana.py', encoding='utf-8').read()
    orden = re.findall(r"addMenu\('([^']+)'\)", fuente)
    assert [m for m in orden if '&' in m] == ['&Archivo', '&Preferencias', 'A&yuda'], orden        # los menus de la barra (sin el submenu de niveles)
    assert '&Juego' not in fuente
    v = ventana.Ventana()
    assert v.a_diseno.t == 'Diseño impresión 3D' and str(v.a_diseno.atajo) == 'Ctrl+D'
    atajos = [str(a.atajo) for a in (v.a_cargar, v.a_guardar, v.a_diseno, v.a_salir, v.a_reiniciar, v.a_alambre, v.a_sobrantes, v.a_celdas,
                                       v.a_vertices, v.a_ayudas, v.a_solucion, v.a_ayuda, v.a_acerca)] + [str(a.atajo) for a in v.a_niveles.values()]
    assert len(set(atajos)) == len(atajos), 'atajos repetidos'
    print('menus del juego: Archivo, Preferencias (antes Juego) y Ayuda; «Diseño impresión 3D» con Ctrl+D, sin atajos repetidos: OK')
    return v

def ir_y_volver(v):
    """Archivo > Diseño impresión 3D oculta el juego y abre el diseñador; Volver al juego (o cerrar) los intercambia."""
    log = []
    v.hide = lambda: log.append('juego oculto'); v.show = lambda: log.append('juego visible'); v.activateWindow = lambda: log.append('juego activo')
    v.a_diseno.triggered.fns[0]()
    w = v._diseno
    assert isinstance(w, VD) and w.juego is v and getattr(w, 'visible', False) and log == ['juego oculto']
    v.a_diseno.triggered.fns[0](); assert v._diseno is w, 'se reutiliza la misma ventana'
    log.clear(); w.a_volver.triggered.fns[0]()
    assert log == ['juego visible', 'juego activo'], log
    assert os.path.exists(D.RUTA_CONFIG), 'al volver se guarda la configuracion'
    print('el juego se oculta al abrir el diseñador, vuelve al usar «Volver al juego» y la ventana se reutiliza: OK')
    return w

def ventana_y_opciones():
    w = nueva()
    assert [w.spins[c].value() for c in ('lado', 'desplazamiento', 'radio_teton', 'largo_teton', 'holgura', 'prof_extra', 'segmentos')] == [30.0, 7.5, 2.7, 3.0, 0.2, 0.4, 32]
    assert w.chk_auto.isChecked() and w.spins['desplazamiento'].on is False and '✔' in w.lbl_avisos.t
    assert 'Ø tetón <b>5.40</b>' in w.lbl_derivados.t and 'Pared entre agujeros' in w.lbl_derivados.t
    w.spins['lado'].setValue(36.0)
    assert w.d.valores['lado'] == 36.0 and w.spins['desplazamiento'].value() == 9.0
    assert any(q[0] == 't' and q[3] == 'Lado del cubo 36 mm' for q in w.planta.prims)
    w.spins['holgura'].setValue(0.3)
    assert any(q[0] == 't' and q[3] == 'holgura 0.3' for q in w.detalle.prims)
    w.chk_auto.setChecked(False); assert w.spins['desplazamiento'].on is True and w.d.valores['desplazamiento_auto'] is False
    w.spins['desplazamiento'].setValue(16.0)
    assert '✖' in w.lbl_avisos.t and 'se salen de la cara' in w.lbl_avisos.t and w.d.malla_vista() is None
    w.vista.dibujar()                                       # con medidas no validas no se dibuja nada, sin fallar
    w.btn_defecto.clicked.fns[0](); assert w.spins['lado'].value() == 30.0 and w.chk_auto.isChecked() and '✔' in w.lbl_avisos.t
    w.spins['holgura'].setValue(0.9); assert '⚠' in w.lbl_avisos.t
    print('opciones de diseño: valores iniciales, medidas derivadas, actualización de las tres vistas, errores, avisos y valores por defecto: OK')

def vistas_y_wireframe():
    w = nueva()
    assert w.vista.pieza.nombre == '21.Cara.01' and w.a_alambre.t == 'Mostrar Wireframe' and not w.vista.alambre
    planta0, detalle0 = list(w.planta.prims), list(w.detalle.prims)
    w.vista.dibujar()
    w.a_alambre.triggered.fns[0](); assert w.a_alambre.t == 'Mostrar Sólido' and w.vista.alambre and w.d.alambre
    w.vista.dibujar(); assert w.planta.prims == planta0 and w.detalle.prims == detalle0        # los planos son siempre de alambre
    w.a_alambre.triggered.fns[0](); assert w.a_alambre.t == 'Mostrar Wireframe' and not w.vista.alambre
    print('vista 3D en sólido (por defecto) y wireframe con F2; los planos no cambian: OK')

def giro_en_la_vista_3d():
    w = nueva(); cam = w.vista.cam; ojo = cam.posicion(); ori0 = w.d.ori
    for fl in flechas_visibles(ojo, (0, 0, 0), 1.4)[:6]:
        c = [(fl['min'][i] + fl['max'][i]) / 2 for i in range(3)]; px, py = pixel(cam, 600, 600, c)
        obj = w.vista.objeto_en(px, py)
        assert obj and w.vista.clicable_en(px, py)
        w.d.ori = ori0; w._al_clic_vista(px, py, 1)
        assert w.d.ori == nueva_orientacion(ori0, obj)
    w.d.ori = ori0; w._al_clic_vista(*pixel(cam, 600, 600, [0.5 * 1.1 + 0.3, 0, 0.4]), 2); assert w.d.ori == ori0       # clic derecho: nada
    print('giro de la pieza en la vista 3D con las mismas zonas calientes del juego: OK')

def ayudas_de_la_vista():
    w = nueva(); cam = w.vista.cam; Tooltip.mostrados.clear()
    w._ayuda_3d((3, 3)); assert 'Pieza 21.Cara.01' in Tooltip.mostrados[-1] and 'wireframe' in Tooltip.mostrados[-1]
    fl = flechas_visibles(cam.posicion(), (0, 0, 0), 1.4)[0]
    px, py = pixel(cam, 600, 600, [(fl['min'][i] + fl['max'][i]) / 2 for i in range(3)])
    w._ayuda_3d((px, py)); assert 'Clic: gira la pieza' in Tooltip.mostrados[-1]
    print('etiquetas de ayuda de la vista 3D (general y de las zonas calientes): OK')

def guardar_y_cargar():
    w = nueva(); w.spins['lado'].setValue(34.0); w.spins['holgura'].setValue(0.25); w.a_alambre.triggered.fns[0]()
    Dialogo.guardar = os.path.join(tmp, 'mi_config.json'); w.a_guardar.triggered.fns[0]()
    assert json.load(open(Dialogo.guardar))['medidas']['lado'] == 34.0
    o = nueva(); Dialogo.abrir = Dialogo.guardar; o.a_cargar.triggered.fns[0]()
    assert o.d.valores['lado'] == 34.0 and o.spins['lado'].value() == 34.0 and o.spins['holgura'].value() == 0.25 and o.vista.alambre
    malo = os.path.join(tmp, 'malo.json'); open(malo, 'w').write('{"a": 1}'); Dialogo.abrir = malo; Aviso.ultimo = None
    o.a_cargar.triggered.fns[0](); assert Aviso.ultimo and 'No se pudo cargar' in Aviso.ultimo[1] and o.d.valores['lado'] == 34.0
    Dialogo.guardar = ''; Dialogo.abrir = ''; w.a_guardar.triggered.fns[0](); o.a_cargar.triggered.fns[0]()        # cancelar los dialogos: no pasa nada
    print('guardar y cargar configuracion desde el menu, con archivo no valido y con dialogo cancelado: OK')

def generar_stl():
    w = nueva(); salida = os.path.join(tmp, 'stl_salida')
    # con errores: avisa y no pregunta la carpeta
    w.chk_auto.setChecked(False); w.spins['desplazamiento'].setValue(13.0); Dialogo.carpeta = salida; Aviso.ultimo = None
    w.a_generar.triggered.fns[0](); assert Aviso.ultimo and 'no se pueden generar' in Aviso.ultimo[1] and not os.path.exists(salida)
    w.btn_defecto.clicked.fns[0]()
    # con avisos: pide confirmacion; si se dice que no, no genera
    w.spins['holgura'].setValue(0.9); Aviso.preguntas.clear(); Aviso.pregunta = 'NO'
    w.a_generar.triggered.fns[0](); assert 'Hay avisos' in Aviso.preguntas[0][1] and not os.path.exists(salida)
    w.btn_defecto.clicked.fns[0]()
    # dialogo de carpeta cancelado
    Dialogo.carpeta = ''; w.a_generar.triggered.fns[0](); assert not os.path.exists(salida)
    # generacion correcta en la carpeta elegida
    Dialogo.carpeta = salida; Aviso.preguntas.clear(); Aplicacion.cursores.clear(); Escritorio.abiertos.clear(); Aviso.pregunta = 'NO'
    w.spins['holgura'].setValue(0.3); w.a_generar.triggered.fns[0]()
    nombres = sorted(os.listdir(salida))
    assert len(nombres) == 29 and nombres[0] == '01_Esquina_01.stl' and 'prueba_ajuste_tetones.stl' in nombres
    assert Aplicacion.cursores == ['espera', 'normal'] and 'Se han generado 29 archivos' in Aviso.preguntas[-1][1] and salida in Aviso.preguntas[-1][1]
    assert Escritorio.abiertos == [] and w.ultima_carpeta == salida
    Aviso.pregunta = 'SI'; w.a_generar.triggered.fns[0](); assert Escritorio.abiertos == [salida]          # «¿Abrir la carpeta?»: sí
    print('generar archivos STL: errores, avisos, carpeta cancelada y generación en la carpeta elegida (29 archivos), con opción de abrirla: OK')

def ayuda_y_acerca():
    w = nueva(); Escritorio.abiertos.clear(); Escritorio.resultado = True
    w.a_ayuda.triggered.fns[0]()
    assert len(Escritorio.abiertos) == 1 and Escritorio.abiertos[0].endswith('ayuda_diseno.html') and os.path.exists(Escritorio.abiertos[0]), Escritorio.abiertos
    real = ventana_diseno.RUTA_AYUDA; ventana_diseno.RUTA_AYUDA = os.path.join(tmp, 'no.html'); Aviso.ultimo = None
    w.a_ayuda.triggered.fns[0](); assert 'No se encuentra' in Aviso.ultimo[1]; ventana_diseno.RUTA_AYUDA = real
    Escritorio.resultado = False; w.a_ayuda.triggered.fns[0](); assert 'No se pudo abrir' in Aviso.ultimo[1]; Escritorio.resultado = True
    Aviso.acerca = None; w.a_acerca.triggered.fns[0]()
    assert 'Versión 1.0' in Aviso.acerca[1] and '<a href="https://github.com/Zontrox01">Luis Miguel Ramos</a>' in Aviso.acerca[1]
    print('menu Ayuda del diseñador: guía en el navegador y Acerca de con versión 1.0 y enlace: OK')

def atajos_y_guia_diseno():
    """Cada opcion y cada atajo del menu del diseñador esta explicado en su guia."""
    guia = open(ventana_diseno.RUTA_AYUDA, encoding='utf-8').read()
    kbds = set(re.findall(r'<kbd>(.*?)</kbd>', guia)); texto = re.sub(r'<[^>]+>', ' ', guia)
    w = nueva()
    for a in (w.a_guardar, w.a_cargar, w.a_generar, w.a_volver, w.a_alambre, w.a_ayuda, w.a_acerca):
        for parte in str(a.atajo).split('+'):
            assert {'Shift': 'Mayús'}.get(parte, parte) in kbds, (a.t, parte)
    for frase in ('Guardar configuración', 'Cargar configuración', 'Generar archivos STL', 'Volver al juego', 'Mostrar Wireframe', 'Acerca de'):
        assert frase in texto, frase
    # los nombres de las opciones coinciden con los de la ventana
    for clave, etiqueta, *_ in D.PARAMETROS:
        assert etiqueta.split(' ')[0] in texto, etiqueta
    print('guia del diseñador: todas las opciones del menu y sus atajos estan explicados: OK')

def menu_y_autoguardado():
    w = nueva()
    acc = [w.a_guardar, w.a_cargar, w.a_generar, w.a_volver, w.a_alambre, w.a_ayuda, w.a_acerca]
    assert [str(a.atajo) for a in acc] == ['Ctrl+S', 'Ctrl+O', 'Ctrl+G', 'Ctrl+W', 'F2', 'Shift+F1', 'Ctrl+F1']
    assert [a.t for a in acc[:4]] == ['Guardar configuración…', 'Cargar configuración…', 'Generar archivos STL…', 'Volver al juego']
    w.spins['lado'].setValue(33.0); o = nueva(); assert o.d.valores['lado'] == 33.0 and o.spins['lado'].value() == 33.0   # recupera la ultima configuracion
    print('menu del diseñador con sus atajos y recuperacion automatica de la última configuración: OK')

if __name__ == '__main__':
    v = menus_del_juego(); ir_y_volver(v)
    ventana_y_opciones(); vistas_y_wireframe(); giro_en_la_vista_3d(); ayudas_de_la_vista(); guardar_y_cargar(); generar_stl(); ayuda_y_acerca(); atajos_y_guia_diseno(); menu_y_autoguardado()
    print('TODO OK')
