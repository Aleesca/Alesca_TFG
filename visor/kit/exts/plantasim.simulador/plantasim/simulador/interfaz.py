"""Ventanas de la aplicación. Los textos y los colores llegan de `informe.mjs`."""

import asyncio
from functools import partial
from pathlib import Path

import carb.input
import numpy as np
import omni.appwindow
import omni.kit.app
import omni.kit.clipboard
import omni.usd
from omni import ui
from omni.kit import imgui
from omni.kit.viewport.utility import get_active_viewport_window
from omni.ui import scene as sc

from .archivos import elegir
from .buscador import llano
from .cabecera import Cabecera, icono
from .campanas import Campanas
from .captura import grabar, guardar_imagen, guardar_presentacion
from .contactos import TRAMO_S
from .resultados import Resultados

DATOS = Path(__file__).resolve().parents[2] / "data"
NADA = ui.color(0, 0, 0, 0)
PISTA = (1600, 24)
PULSO_PX = 5
ESTADO_PX = 28
FRANJA_PX = 40  # panel lateral plegado
CURSOR_PX = 3
REPARACION_MAX_S = 28800
DIA_S = 86400
# Columnas del panel de existencias, con su ancho.
EXISTENCIAS = (
    ("Bastidores", 80),
    ("Preformas", 70),
    ("Terminado", 72),
    ("Vacíos", 52),
    ("En marcha", 72),
    ("Recibidos", 70),
    ("Expedidos", 72),
)


def estilo(oscuro):
    def color(claro, negro):
        return ui.color(negro if oscuro else claro)

    tinta = color("#17242b", "#f0f3f5")
    tenue = color("#56666e", "#b1bac1")
    papel = color("#ffffff", "#08090b")
    raya = color("#d3dadd", "#394047")
    pasa = color("#edf1f2", "#20252a")
    seleccion = color("#d6e0e4", "#293e49")
    panel = color("#17242b", "#262b31")
    realce = color("#2c3f49", "#c5d2db")
    cinta = color("#f4f6f7", "#14171a")
    acento = ui.color("#1f8fd6")
    return {
        "Rectangle::fondo": {"background_color": papel},
        "Rectangle::tirador": {"background_color": realce},
        "Rectangle::titulo": {"background_color": panel},
        "Rectangle::cinta": {"background_color": cinta},
        "Rectangle::acento": {"background_color": acento},
        "Image::acento": {"color": acento},
        "Image::plegar": {"color": tenue},
        "Label::marca": {"color": ui.color.white, "font_size": 16},
        "Label::documento": {"color": ui.color("#b1bac1"), "font_size": 14},
        "Label::pie": {"color": tenue, "font_size": 12},
        "Label::cuello": {"color": acento, "font_size": 13},
        "Label::cifra": {"color": tinta, "font_size": 20},
        "Label::cifra_sm": {"color": tinta, "font_size": 17},
        "Label::acento": {"color": acento, "font_size": 13},
        "Rectangle::tarjeta": {
            "background_color": cinta,
            "border_width": 1,
            "border_color": raya,
            "border_radius": 6,
        },
        "Rectangle::tarjeta_activa": {
            "background_color": seleccion,
            "border_width": 1,
            "border_color": acento,
            "border_radius": 6,
        },
        "Button::segmento": {
            "background_color": cinta,
            "border_width": 1,
            "border_color": raya,
            "border_radius": 5,
            "padding": 6,
            "margin": 0,
        },
        "Button::segmento:hovered": {"background_color": pasa},
        "Button::segmento:checked": {
            "background_color": seleccion,
            "border_color": acento,
        },
        "Button.Label::segmento": {"color": tenue, "font_size": 14},
        "Button.Label::segmento:checked": {"color": tinta, "font_size": 14},
        "Button::archivo": {"background_color": acento, "border_radius": 0, "padding": 10},
        "Button::archivo:hovered": {"background_color": ui.color("#3aa3e6")},
        "Button.Label::archivo": {"color": ui.color.white},
        "Button::pestana": {"border_radius": 0, "padding": 10},
        "Button::pestana:hovered": {"background_color": ui.color("#47565e")},
        "Button::pestana:selected": {"background_color": cinta},
        "Button.Label::pestana": {"color": ui.color("#d5dce0")},
        "Button.Label::pestana:selected": {"color": tinta},
        "Button::mando": {"border_radius": 0},
        "Button::mando:hovered": {"background_color": ui.color("#47565e")},
        "Button.Image::mando": {"color": ui.color("#d5dce0")},
        "Button::salir": {"border_radius": 0},
        "Button::salir:hovered": {"background_color": ui.color("#c42b1c")},
        "Button.Image::salir": {"color": ui.color("#d5dce0")},
        "Button::orden": {"padding": 4, "stack_direction": ui.Direction.TOP_TO_BOTTOM},
        "Button::orden:hovered": {"background_color": pasa},
        "Button::orden:selected": {"background_color": seleccion},
        "Button.Label::orden": {"font_size": 13, "alignment": ui.Alignment.CENTER},
        "Button.Label::orden:disabled": {"font_size": 13, "color": ui.color("#93a0a6")},
        "Button.Image::orden": {"color": tinta, "alignment": ui.Alignment.CENTER},
        "Button.Image::orden:selected": {"color": acento},
        "Button.Image::orden:disabled": {"color": ui.color("#6d7a81")},
        "Button.Image::paso": {"color": tinta},
        "Button.Image::paso:disabled": {"color": ui.color("#6d7a81")},
        "Button::marcha": {"background_color": acento, "border_radius": 6},
        "Button::marcha:hovered": {"background_color": ui.color("#3aa3e6")},
        "Button.Image::marcha": {"color": ui.color.white},
        "Label::aviso": {"color": ui.color("#ff8faa" if oscuro else "#b33961")},
        "CollapsableFrame": {
            "background_color": papel,
            "secondary_color": papel,
            "color": tinta,
            "font_size": 15,
        },
        "Rectangle::menu": {"background_color": cinta, "border_width": 1, "border_color": raya},
        "Image::menu": {"color": tenue},
        "Window": {"background_color": papel, "border_width": 0, "padding": 0},
        "Label": {"color": tinta, "font_size": 15},
        "Label::tenue": {"color": tenue, "font_size": 13},
        "Label::titulo": {"color": tinta, "font_size": 19},
        "Label::grupo": {"color": tinta, "font_size": 16},
        "Label::hora": {"color": tinta, "font_size": 22},
        "Button": {"background_color": NADA, "border_radius": 4, "padding": 6, "margin": 0},
        "Button:hovered": {"background_color": pasa},
        "Button.Label": {"color": tinta, "font_size": 15},
        "Button.Label:disabled": {"color": ui.color("#93a0a6")},
        "Button:checked": {"background_color": tinta},
        "Button.Label:checked": {"color": papel},
        "Button::principal": {"background_color": acento},
        "Button::principal:hovered": {"background_color": ui.color("#3aa3e6")},
        "Button.Label::principal": {"color": ui.color.white},
        "Rectangle::raya": {"background_color": raya},
        "Rectangle::fila": {"background_color": NADA},
        "Rectangle::fila:hovered": {"background_color": pasa},
        "Rectangle::fila:selected": {"background_color": seleccion},
        "Rectangle::papel": {"background_color": papel, "border_radius": 5},
        "Rectangle::tinta": {"background_color": tinta},
        "Field": {
            "background_color": pasa,
            "color": tinta,
            "border_radius": 4,
            "padding": 6,
            "font_size": 15,
        },
        "ComboBox": {
            "background_color": pasa,
            "secondary_color": pasa,
            "color": tinta,
            "font_size": 15,
            "border_radius": 4,
            "selected_color": raya,
            "secondary_selected_color": tinta,
            "padding": 5,
        },
        "CheckBox": {
            "background_color": pasa,
            "color": tinta,
            "font_size": 14,
            "border_width": 1,
            "border_color": tenue,
        },
        "ScrollingFrame": {"background_color": NADA, "secondary_color": raya, "scrollbar_size": 8},
    }


def tono(rgb, alfa=1.0):
    return ui.color((rgb >> 16 & 255) / 255, (rgb >> 8 & 255) / 255, (rgb & 255) / 255, alfa)


def reloj(t):
    t = int(t % DIA_S)
    return f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"


def formato(n):
    return f"{n:g}".replace(".", ",")


class Interfaz:
    def __init__(self, simulador):
        self.s = simulador
        self.tareas = set()
        self.filas = []
        self.escribiendo = False
        self.apretado, self.tocada = 0, None
        self.en_lienzo = self.girando = False
        self.grabando = self.arrastra = False
        self.ver_inventario = False
        self.caso = self.lista_contactos = self.revision = None
        ajustes = carb.settings.get_settings()
        ajustes.set("/app/viewport/grid/enabled", False)
        ajustes.set("/persistent/app/viewport/displayOptions", 0)
        # Los paneles se tocan. La sombra de cada ventana ensuciaría la de al lado.
        imgui.acquire_imgui().push_style_color(
            imgui.StyleColor.WindowShadow, carb.Float4(0, 0, 0, 0)
        )
        self.visor = get_active_viewport_window()
        self.oscuro = True
        self.estilo = estilo(self.oscuro)
        self.cabecera = Cabecera(self)
        self.resultados = Resultados(self)
        self.campanas = Campanas(self)
        self.modo_visto = None
        self.filtrado = None  # estado elegido en la barra de estado
        self._ventanas()
        self._lienzo()
        self.cabecera.integrar()
        simulador.al_cambiar["turno"].append(self._turno)
        simulador.al_cambiar["vista"].append(self._vista)
        simulador.al_cambiar["objeto"].append(self._objeto)
        simulador.al_cambiar["cuadro"].append(self._cuadro)
        simulador.al_cambiar["error"].append(self.avisar)
        ventana = omni.appwindow.get_default_app_window()
        self.teclado, self.raton = ventana.get_keyboard(), ventana.get_mouse()
        self.entrada = carb.input.acquire_input_interface()
        # La rueda cambia solo la apertura. Evitar que Kit aplique otro zoom al mismo evento.
        ajustes.destroy_item("/exts/omni.kit.viewport.window/bindings/camera/ZoomScrollGesture")
        self.rueda = self.entrada.subscribe_to_input_events(self._rueda, device=self.raton, order=0)
        self.teclas = self.entrada.subscribe_to_keyboard_events(self.teclado, self._tecla)
        self.sondeo = (
            omni.kit.app.get_app()
            .get_update_event_stream()
            .create_subscription_to_pop(self._raton, name="plantasim ratón")
        )
        contexto = omni.usd.get_context()
        self.eleccion = contexto.get_stage_event_stream().create_subscription_to_pop_by_type(
            int(omni.usd.StageEventType.SELECTION_CHANGED),
            self._elegido,
            name="plantasim selección",
        )
        self._turno()

    def lanzar(self, tarea):
        async def vigilar():
            try:
                await tarea
            except ValueError as error:
                self.avisar(str(error))
            except OSError as error:
                self.avisar(f"No se ha podido guardar {error.filename}")

        t = asyncio.ensure_future(vigilar())
        self.tareas.add(t)
        t.add_done_callback(self.tareas.discard)
        return t

    def avisar(self, texto):
        self.visor._post_toast_message(texto, "plantasim")
        self._rotular_marcha()

    def _rotular_marcha(self):
        dibujo = "reproducir" if self.s.pausa else "pausar"
        if dibujo != self.dibujo_marcha:
            self.dibujo_marcha = dibujo
            self.marcha.image_url = icono(dibujo)
            self.marcha.tooltip = f"{dibujo.capitalize()} (espacio)"

    # Disposición
    def _ventanas(self):
        fijas = (
            ui.WINDOW_FLAGS_NO_SCROLLBAR
            | ui.WINDOW_FLAGS_NO_TITLE_BAR
            | ui.WINDOW_FLAGS_NO_RESIZE
            | ui.WINDOW_FLAGS_NO_MOVE
            | ui.WINDOW_FLAGS_NO_CLOSE
            | ui.WINDOW_FLAGS_NO_COLLAPSE
        )
        construir = {
            "Cabecera": self.cabecera.construir,
            "Puestos": self._lista,
            "Puesto": self._ficha,
            "Turno": self._tiempo,
            "Estado": self._barra_de_estado,
        }
        self.anchos = {"Puestos": None, "Puesto": None}
        self.redimensionando = None
        self.tiradores = {}
        self.laterales = {}  # contenido de cada panel y franja que queda al plegarlo
        self.ventanas = {}
        for nombre, cuerpo in construir.items():
            v = self.ventanas[nombre] = ui.Window(
                nombre, flags=fijas | ui.WINDOW_FLAGS_NO_DOCKING, padding_x=0, padding_y=0
            )
            v.frame.set_style(self.estilo)
            with v.frame, ui.ZStack():
                ui.Rectangle(name="fondo")
                if nombre in self.anchos:
                    with ui.HStack() as entero:
                        if nombre == "Puesto":
                            self._separador(nombre)
                        with ui.Frame():
                            cuerpo()
                        if nombre == "Puestos":
                            self._separador(nombre)
                    self.laterales[nombre] = entero, self._franja(nombre)
                else:
                    cuerpo()
        self.visor.flags = fijas | ui.WINDOW_FLAGS_NO_DOCKING
        self.visor.undock()
        self.visor.padding_x = self.visor.padding_y = 0
        self._colocar()
        self.tamano = (
            omni.kit.app.get_app()
            .get_update_event_stream()
            .create_subscription_to_pop(self._colocar, name="plantasim ventanas")
        )

    def _separador(self, nombre):
        def empezar(x, y, boton, *_):
            if boton == 0:
                inicio = self.entrada.get_mouse_coords_pixel(self.raton)[0]
                self.redimensionando = nombre, inicio, self.ventanas[nombre].width

        with ui.ZStack(width=10):
            with ui.HStack():
                ui.Spacer()
                ui.Rectangle(width=1, name="raya")
                ui.Spacer()
            with ui.HStack(visible=False) as tirador:
                ui.Spacer()
                ui.Rectangle(width=2, name="tirador")
                ui.Spacer()
            borde = ui.Rectangle(
                opaque_for_mouse_events=True,
                style={"background_color": NADA},
                mouse_pressed_fn=empezar,
            )
            self.tiradores[nombre] = borde, tirador

    def _franja(self, nombre):
        with ui.HStack(visible=False) as franja:
            if nombre == "Puesto":
                ui.Rectangle(width=1, name="raya")
            with ui.VStack():
                ui.Spacer(height=10)
                with ui.HStack(height=32):
                    ui.Spacer()
                    self._plegador(nombre, "_plegada", "Mostrar")
                    ui.Spacer()
                ui.Spacer()
            if nombre == "Puestos":
                ui.Rectangle(width=1, name="raya")
        return franja

    def _plegador(self, nombre, variante="", verbo="Ocultar"):
        dibujo, texto = {
            "Puestos": ("izquierda", "la lista (Ctrl+B)"),
            "Puesto": ("derecha", "la ficha"),
        }[nombre]
        ui.Button(
            name="paso",
            image_url=icono(dibujo + variante),
            image_width=18,
            image_height=18,
            width=32,
            tooltip=f"{verbo} {texto}",
            clicked_fn=partial(self.panel, nombre),
        )

    def desplegado(self, nombre):
        return self.laterales[nombre][0].visible

    def panel(self, nombre):
        entero, franja = self.laterales[nombre]
        entero.visible, franja.visible = franja.visible, entero.visible
        self.recolocar()

    def recolocar(self):
        self._medida = None
        self._colocar()

    def _colocar(self, *_):
        ancho, alto = ui.Workspace.get_main_window_width(), ui.Workspace.get_main_window_height()
        if (
            (ancho, alto) == getattr(self, "_medida", None)
            or ancho < 10
            or self.grabando  # los fotogramas del vídeo son todos iguales
        ):
            return
        self._medida = (ancho, alto)
        self.cabecera.al_medir()

        def lateral(nombre, normal):
            if not self.desplegado(nombre):
                return FRANJA_PX
            return min(self.anchos[nombre] or normal, int(ancho * 0.32))

        lista = lateral("Puestos", 272 if ancho > 1240 else 224)
        ficha = lateral("Puesto", 304 if ancho > 1240 else 250)
        arriba, abajo = self.cabecera.alto, 86 + ESTADO_PX
        cajas = {
            "Cabecera": (0, 0, ancho, arriba),
            "Puestos": (0, arriba, lista, alto - arriba - abajo),
            "Puesto": (ancho - ficha, arriba, ficha, alto - arriba - abajo),
            "Turno": (0, alto - abajo, ancho, abajo - ESTADO_PX),
            "Estado": (0, alto - ESTADO_PX, ancho, ESTADO_PX),
        }
        for nombre, caja in cajas.items():
            self._situar(self.ventanas[nombre], *caja)
        self._situar(self.visor, lista, arriba, ancho - lista - ficha, alto - arriba - abajo)
        self.visor.viewport_api.fill_frame = True

    @staticmethod
    def _situar(ventana, x, y, ancho, alto):
        ventana.position_x, ventana.position_y, ventana.width, ventana.height = x, y, ancho, alto

    def _lista(self):
        with ui.VStack():
            ui.Spacer(height=10)
            with ui.HStack(height=32):
                ui.Spacer(width=4)
                self._plegador("Puestos")
                ui.Spacer(width=4)
                with ui.ZStack():
                    self.buscador = ui.StringField()
                    self.pista_busqueda = ui.Label("  Buscar puesto", name="tenue")
                ui.Spacer(width=12)
            modelo = self.buscador.model
            modelo.add_value_changed_fn(lambda _: self._filtrar())
            modelo.add_begin_edit_fn(lambda _: setattr(self, "escribiendo", True))
            modelo.add_end_edit_fn(self._buscado)
            ui.Spacer(height=6)
            with ui.HStack(height=26, spacing=8):
                ui.Spacer(width=14)
                with ui.VStack(width=0):
                    ui.Spacer()
                    self.solo_alertas = ui.CheckBox(width=18, height=18)
                    ui.Spacer()
                ui.Label("Solo alertas")
                self.n_alertas = ui.Label("", width=30)
            self.solo_alertas.model.add_value_changed_fn(lambda _: self._filtrar())
            ui.Spacer(height=4)
            self.vacio = ui.Label(
                "", name="tenue", height=24, alignment=ui.Alignment.CENTER, visible=False
            )
            self.rollo = ui.ScrollingFrame(
                horizontal_scrollbar_policy=ui.ScrollBarPolicy.SCROLLBAR_ALWAYS_OFF
            )
            with self.rollo:
                self.grupos = ui.VStack(height=0)

    def _ficha(self):
        with ui.HStack():
            ui.Rectangle(width=1, name="raya")
            ui.Spacer(width=16)
            with ui.VStack():
                ui.Spacer(height=10)
                with ui.HStack(height=32):
                    self.nombre = ui.Label("", name="titulo", elided_text=True)
                    self.acercar = ui.Button(
                        "Acercar",
                        width=0,
                        visible=False,
                        clicked_fn=self._acercar,
                    )
                    ui.Spacer(width=4)
                    self._plegador("Puesto")
                    ui.Spacer(width=4)
                self.equipo = ui.Label("", name="tenue", height=20, elided_text=True)
                ui.Spacer(height=12)
                with ui.HStack(height=22, spacing=8):
                    self.forma = self.simbolo("libre")
                    self.estado = ui.Label("", width=0)
                    ui.Spacer()
                    self.resto = ui.Label("", width=0)
                    ui.Spacer(width=14)
                ui.Spacer(height=6)
                with ui.HStack(height=4):
                    with ui.ZStack():
                        ui.Rectangle(name="raya")
                        with ui.HStack():
                            self.hecho = ui.Rectangle(name="tinta", width=0)
                            ui.Spacer()
                    ui.Spacer(width=14)
                ui.Spacer(height=12)
                self.datos = ui.VStack(height=0, spacing=3)
                ui.Spacer(height=14)
                self.sub = ui.Label("", name="grupo", height=24)
                with ui.ScrollingFrame(
                    horizontal_scrollbar_policy=ui.ScrollBarPolicy.SCROLLBAR_ALWAYS_OFF
                ) as self.rollo_fases:
                    self.fases = ui.VStack(height=0)
                ui.Rectangle(height=1, name="raya")
                with (
                    ui.CollapsableFrame(
                        "Notas técnicas",
                        collapsed=True,
                        height=0,
                    ),
                    ui.VStack(height=0, spacing=6),
                ):
                    self.nota = ui.Label("", name="tenue", word_wrap=True, height=0)
                    self.ciclo = ui.Label("", name="tenue", height=0)
                    ui.Spacer(height=8)

    def _tiempo(self):
        with ui.VStack():
            ui.Rectangle(height=1, name="raya")
            with ui.HStack(spacing=12):
                ui.Spacer(width=4)
                with ui.VStack(width=0):
                    ui.Spacer()
                    with ui.HStack(height=36, spacing=12):
                        with ui.HStack(width=0, spacing=2):
                            self._paso("inicio", lambda: self.s.mover(self.s.turno["inicio_s"]))
                            self.previa = self._paso("previa", lambda: self._salto(0))
                            self.dibujo_marcha = None
                            self.marcha = ui.Button(
                                name="marcha",
                                image_width=18,
                                image_height=18,
                                width=42,
                                clicked_fn=self._alternar,
                            )
                            self.proxima = self._paso("proxima", lambda: self._salto(1))
                            self._paso("fin", lambda: self.s.mover(self.s.turno["fin_s"]))
                        with ui.VStack(width=0):
                            self.reloj = ui.Label("", name="hora", width=88)
                            self.fecha = ui.Label("", name="tenue", width=0, height=14)
                        self.velocidades = ui.Frame(width=84)
                    ui.Spacer()
                with ui.VStack():
                    ui.Spacer(height=8)
                    self.marcas = ui.ZStack(height=14)
                    with ui.ZStack(height=30):
                        with ui.VStack():
                            ui.Spacer(height=3)
                            self.pista = ui.ByteImageProvider()
                            ui.ImageWithProvider(
                                self.pista,
                                fill_policy=ui.IwpFillPolicy.IWP_STRETCH,
                                height=PISTA[1],
                            )
                        self.cursor = ui.Placer(offset_x=ui.Percent(0), draggable=False)
                        with self.cursor:
                            ui.Rectangle(width=CURSOR_PX, name="tinta")
                        self.barra = ui.Rectangle(
                            style={"background_color": NADA}, opaque_for_mouse_events=True
                        )
                        self.barra.set_mouse_pressed_fn(
                            lambda x, _y, boton, _m: self._pulsar_pista(x, boton)
                        )
                        self.barra.set_mouse_moved_fn(
                            lambda x, *_: self._arrastrar(x, self.arrastra)
                        )
                    self.horas = ui.HStack(height=18)
                    ui.Spacer()
                ui.Spacer(width=22)

    @staticmethod
    def _paso(dibujo, orden):
        return ui.Button(
            name="paso",
            image_url=icono(dibujo),
            image_width=18,
            image_height=18,
            width=32,
            tooltip={"inicio": "Ir al principio", "fin": "Ir al final"}.get(dibujo, ""),
            clicked_fn=orden,
        )

    def _barra_de_estado(self):
        with ui.ZStack():
            ui.Rectangle(name="cinta")
            with ui.VStack():
                ui.Rectangle(height=1, name="raya")
                with ui.HStack():
                    ui.Spacer(width=6)
                    self.leyenda = ui.HStack(width=0)
                    ui.Spacer()
                    self.selector_mapa = ui.ComboBox(
                        0,
                        "Sin mapa",
                        "Utilización (%)",
                        "Bloqueo (min)",
                        "Espera de personal (min)",
                        "Δ Uso (puntos)",
                        "Δ Bloqueo (min)",
                        "Δ Espera (min)",
                        width=190,
                    ).model
                    self.selector_mapa.add_item_changed_fn(lambda *_: self._mapa())
                    self.lectura = ui.Label("", name="tenue", width=0)
                    ui.Spacer(width=14)

    def _lienzo(self):
        """Rótulos de los bloques, panel de existencias y botón para detener la grabación, sobre la imagen."""
        with self.visor.get_frame("plantasim.rotulos"):
            self.rotulos = sc.SceneView()
            self.visor.viewport_api.add_scene_view(self.rotulos)
        marco = self.marco = self.visor.get_frame("plantasim.botones")
        marco.set_style(self.estilo)
        with marco, ui.ZStack():
            with ui.VStack():
                ui.Spacer(height=12)
                with ui.HStack(height=34):
                    ui.Spacer()
                    self.detener = ui.Button(
                        "Detener grabación",
                        width=0,
                        visible=False,
                        clicked_fn=lambda: setattr(self, "grabando", False),
                        style={
                            "Button": {"background_color": ui.color("#b33961")},
                            "Button.Label": {"color": ui.color.white},
                        },
                    )
                    ui.Spacer(width=12)
                with ui.HStack(height=0):
                    ui.Spacer(width=12)
                    self.existencias = ui.ZStack(width=0, height=0, visible=False)
                    with self.existencias:
                        ui.Rectangle(name="papel")
                        with ui.HStack(width=0):
                            ui.Spacer(width=12)
                            with ui.VStack(width=0, height=0):
                                ui.Spacer(height=8)
                                self.tabla = ui.VStack(width=0, height=0, spacing=2)
                                ui.Spacer(height=8)
                            ui.Spacer(width=12)
                    ui.Spacer()
                ui.Spacer()
            self.resultados.construir()
            self.campanas.construir()

    def simbolo(self, estado, lado=11):
        """Dibujo del estado, distinto en forma y en color. `source_url` y el estilo cambian con él."""
        with ui.VStack(width=lado):
            ui.Spacer()
            imagen = ui.Image(width=lado, height=lado)
            ui.Spacer()
        self._pintar(imagen, estado)
        return imagen

    def _pintar(self, imagen, estado):
        imagen.source_url = str(DATOS / f"{estado}.svg")
        imagen.set_style({"color": tono(self.s.turno["colores"][estado])})

    # Contenido
    def _turno(self):
        turno = self.s.turno
        if self.revision:
            self._dejar_contactos(self.revision)
        self.cabecera.turno()
        self.diferencia = None
        if self.selector_mapa.get_item_value_model().as_int > 3:
            self.selector_mapa.get_item_value_model().as_int = 0
        if not self.filas:
            self._puestos()
            self._rotular()
        self._mapa()
        self.marcas.clear()
        largo = turno["fin_s"] - turno["inicio_s"]
        with self.marcas:
            for a in turno["averias"]:
                with ui.Placer(offset_x=ui.Percent(100 * (a["t"] - turno["inicio_s"]) / largo)):
                    ui.Image(
                        str(DATOS / "averia.svg"),
                        width=12,
                        height=12,
                        style={"color": tono(turno["colores"]["incidentes"]), "margin_width": 0},
                        tooltip="Avería en " + turno["puestos"][a["i"]]["nombre"],
                        mouse_pressed_fn=lambda *_, a=a: self._ir(a),
                    )
        self.horas.clear()
        with self.horas:
            *horas, ultima = turno["horas"]
            for texto in horas:
                ui.Label(texto, name="tenue", width=ui.Fraction(1))
            ui.Label(ultima, name="tenue", width=0)
        self._objeto()

    def marcar_huecos(self, marcas):
        self.s.marcar(marcas)
        self._leyenda()
        self.cabecera.marcar()

    def _objeto(self):
        """Lo elegido puede ser una máquina o un bastidor o un camión, que se recorre por sus movimientos."""
        s = self.s
        que = {"bastidor": "Movimiento", "camion": "Fase"}.get(s.objeto and s.objeto[0], "Avería")
        self.previa.tooltip, self.proxima.tooltip = f"{que} anterior", f"{que} siguiente"
        self.acercar.visible = bool(s.objeto)
        for i, f in enumerate(self.filas):
            f["fondo"].selected = i == s.seleccion and not s.objeto

    def _puestos(self):
        turno = self.s.turno
        self.filas = [None] * len(turno["puestos"])
        self.secciones = []
        with self.grupos:
            for linea, indices in turno["lineas"]:
                seccion = ui.VStack(height=0)
                plegada = {"indices": indices, "marco": seccion, "abierta": True}
                with seccion:
                    with ui.ZStack(height=32):
                        ui.Rectangle(
                            name="fila", mouse_pressed_fn=lambda *_, p=plegada: self._plegar(p)
                        )
                        with ui.HStack(spacing=4):
                            ui.Spacer(width=4)
                            with ui.VStack(width=14):
                                ui.Spacer()
                                plegada["flecha"] = ui.Image(
                                    icono("abierto"), width=14, height=14, name="plegar"
                                )
                                ui.Spacer()
                            ui.Label(linea, name="grupo", elided_text=True)
                            plegada["alertas"] = ui.Label("", name="aviso", width=0)
                            ui.Label(str(len(indices)), name="tenue", width=0)
                            ui.Spacer(width=10)
                    for i in indices:
                        p = turno["puestos"][i]
                        caja = ui.ZStack(height=28)
                        with caja:
                            fondo = ui.Rectangle(
                                name="fila", mouse_pressed_fn=lambda *_, i=i: self.s.elegir(i)
                            )
                            with ui.HStack(spacing=9):
                                ui.Spacer(width=14)
                                forma = self.simbolo("libre")
                                ui.Label(p["nombre"], elided_text=True)
                                dato = ui.Label(p["bloque"], name="tenue", width=0)
                                ui.Spacer(width=6)
                        self.filas[i] = {
                            "caja": caja,
                            "fondo": fondo,
                            "forma": forma,
                            "dato": dato,
                            "bloque": p["bloque"],
                            "estado": "libre",
                            "texto": llano(p["nombre"] + " " + p["bloque"]),
                        }
                self.secciones.append(plegada)

    def _plegar(self, seccion):
        seccion["abierta"] = not seccion["abierta"]
        seccion["flecha"].source_url = icono("abierto" if seccion["abierta"] else "cerrado")
        self._filtrar()

    def ir_a_vista(self, modo):
        if modo == "foco" and not self.s.ocupado:
            if self.s.modo == "foco":
                self.s.elegir((self.s.seleccion + 1) % len(self.s.turno["puestos"]))
                return
            self.s.objeto = None
        self.s.ver(modo)

    def _rotular(self):
        self.etiquetas = []
        self.indicadores = []
        with self.rotulos.scene:
            for puesto in self.s.turno["puestos"]:
                x, y, z = puesto["centro"]
                lugar = sc.Transform(
                    transform=sc.Matrix44.get_translation_matrix(x, max(y, 4), z),
                    look_at=sc.Transform.LookAt.CAMERA,
                    visible=False,
                )
                with lugar, sc.Transform(scale_to=sc.Space.SCREEN):
                    fondo = sc.Rectangle(34, 15)
                    cifra = sc.Label(
                        "", alignment=ui.Alignment.CENTER, color=ui.color.white, size=10
                    )
                self.indicadores.append((lugar, fondo, cifra))
            for r in self.s.turno["rotulos"]:
                lugar = sc.Transform(
                    transform=sc.Matrix44.get_translation_matrix(*r["p"]),
                    look_at=sc.Transform.LookAt.CAMERA,
                )
                with lugar, sc.Transform(scale_to=sc.Space.SCREEN):
                    medio, alto = 4 * len(r["texto"]) + 14, 20
                    fondo = sc.Rectangle(
                        2 * medio,
                        alto,
                        color=self.estilo["Rectangle::fondo"]["background_color"],
                        visible=False,
                    )
                    marca = sc.Rectangle(9, 9, color=ui.color.white, visible=False)
                    texto = sc.Label(
                        r["texto"],
                        alignment=ui.Alignment.CENTER,
                        color=ui.color("#17242bb0"),
                        size=11,
                    )
                self.etiquetas.append(
                    {
                        **r,
                        "lugar": lugar,
                        "fondo": fondo,
                        "marca": marca,
                        "label": texto,
                        "peor": None,
                    }
                )

    def elegir_mapa(self, indice):
        """Activa o desactiva un mapa 3D desde la cinta y abre la nave si es necesario."""
        actual = self.selector_mapa.get_item_value_model().as_int
        nuevo = 0 if indice and actual == indice else indice
        if nuevo > 3 and not self.diferencia:
            self.lanzar(self.comparar())
            return
        if nuevo and self.s.aerea and not self.s.abierta:
            self.s.alternar_cubierta()
        self.selector_mapa.get_item_value_model().as_int = nuevo
        self._mapa()

    def _mapa(self):
        if not hasattr(self, "indicadores"):
            return
        indice = self.selector_mapa.get_item_value_model().as_int
        if indice > 3 and not self.diferencia:
            self.selector_mapa.get_item_value_model().as_int = 0
            self.avisar("Elige la referencia A en Simulación / Comparar B - A")
            return
        for r in self.etiquetas:
            r["lugar"].visible = not indice
        if not indice:
            for lugar, _, _ in self.indicadores:
                lugar.visible = False
            self.cabecera.marcar()
            return
        valores = (
            [fila[indice - 4] for fila in self.diferencia["valores"]]
            if indice > 3
            else [p["mapa"][indice - 1] for p in self.s.turno["puestos"]]
        )
        escala = 100 if indice == 1 else max(map(abs, valores)) or 1
        for (lugar, fondo, cifra), valor in zip(self.indicadores, valores, strict=True):
            lugar.visible = True
            nivel = abs(valor) / escala
            fondo.color = ui.color(0.08 + 0.65 * nivel, 0.30 - 0.18 * nivel, 0.46 - 0.32 * nivel)
            if indice > 3:
                fondo.color = ui.color(
                    0.25 + 0.5 * nivel * (valor > 0), 0.25, 0.25 + 0.5 * nivel * (valor < 0)
                )
            if indice == 1:
                cifra.text = f"{valor:.0f}%"
            elif indice == 4:
                cifra.text = f"{valor:+.0f}"
            else:
                cifra.text = f"{valor:+.1f}" if indice > 3 else f"{valor:.1f}"
        self.cabecera.marcar()

    def inventario(self):
        self.ver_inventario = not self.existencias.visible
        self.existencias.visible = self.ver_inventario
        self.cabecera.marcar()

    def interior(self):
        self.s.ver_interior(not self.s.interior)
        self.cabecera.marcar()

    def colorear(self, visible):
        self.s.colorear(visible)
        self.cabecera.marcar()

    def _vista(self):
        s = self.s
        if s.modo != self.modo_visto:
            self.modo_visto = s.modo
            self.cabecera.seguir(s.modo)
        self.cabecera.marcar()
        self.rotulos.visible = s.aerea and s.abierta
        self.existencias.visible = s.modo in s.turno["recinto"] and self.ver_inventario
        self._leyenda()
        self.nota.text = s.vista["nota"]
        self._elegir_velocidad(s.vista["velocidades"]["valores"])
        self._objeto()
        self._pista(s.vista["pista"])

    def _leyenda(self):
        self.leyenda.clear()
        self.cuentas, self.fichas, self.ultimos = {}, {}, None
        with self.leyenda:
            for x in self.s.leyenda():
                k = x.get("k")
                with ui.ZStack(width=0):
                    if k:
                        self.fichas[k] = ui.Rectangle(
                            name="fila",
                            selected=k == self.filtrado,
                            tooltip="Dejar en la lista solo los puestos en este estado",
                            mouse_pressed_fn=lambda *_, k=k: self._por_estado(k),
                        )
                    with ui.HStack(width=0, spacing=6):
                        ui.Spacer(width=4)
                        if k:
                            self.simbolo(k)
                        else:
                            with ui.VStack(width=11):
                                ui.Spacer()
                                ui.Rectangle(
                                    height=11,
                                    style={"background_color": tono(x["tono"]), "border_radius": 2},
                                )
                                ui.Spacer()
                        ui.Label(x["texto"], width=0, style={"font_size": 14})
                        if k:
                            self.cuentas[k] = ui.Label("", width=20, style={"font_size": 14})
                        ui.Spacer(width=4)

    def _por_estado(self, estado):
        """Filtra la lista por un estado. Al repetirlo se quita el filtro."""
        self.filtrado = None if estado == self.filtrado else estado
        if self.filtrado and not self.desplegado("Puestos"):
            self.panel("Puestos")
        for k, ficha in self.fichas.items():
            ficha.selected = k == self.filtrado
        self._filtrar()

    def _elegir_velocidad(self, valores):
        s = self.s
        self.velocidades.clear()
        with self.velocidades:
            combo = ui.ComboBox(
                valores.index(s.velocidad) if s.velocidad in valores else 0,
                *(formato(v) + "×" for v in valores),
            )
        combo.model.add_item_changed_fn(
            lambda m, _: s.acelerar(valores[m.get_item_value_model().as_int])
        )

    def _pista(self, barras):
        """Turno del puesto elegido. La altura también distingue el estado."""
        self.barras = barras
        self.dibujar_pista(self.pista, barras)

    def dibujar_pista(self, proveedor, barras):
        ancho, alto = PISTA
        imagen = np.zeros((alto, ancho, 4), np.uint8)
        for b in barras:
            rgb = self.s.turno["colores"][b["k"]]
            a = int(b["a"] * ancho)
            fin = max(a + 1, round(b["b"] * ancho))
            imagen[round(alto * (1 - b["alto"])) :, a:fin] = (
                rgb >> 16 & 255,
                rgb >> 8 & 255,
                rgb & 255,
                255,
            )
        proveedor.set_data_array(imagen, [ancho, alto])

    def _cuadro(self):
        s, c = self.s, self.s.cuadro
        turno = s.turno
        self.reloj.text, self.fecha.text = c["hora"], c["fecha"]
        self._rotular_marcha()
        # Al final del turno el cursor también cabe en la pista. Si no, la ensancharía.
        cabe = 100 * max(0, 1 - CURSOR_PX / max(self.barra.computed_width, 1))
        self.cursor.offset_x = ui.Percent(
            cabe * (c["t"] - turno["inicio_s"]) / (turno["fin_s"] - turno["inicio_s"])
        )
        self.lectura.text = c["lectura"]
        self.cabecera.cuadro(c["produccion"])
        self.resto.text = c["resto"]
        self.hecho.width = ui.Percent(100 * c["hecho"])
        self._estados(c["estados"])
        if c["ficha"]:
            self._rellenar(c["ficha"])
        if c["resumen"]:
            self._existencias(c["resumen"])
        previa, proxima = c["saltos"] or self._averias()
        self.previa.enabled, self.proxima.enabled = previa is not None, proxima is not None

    def _existencias(self, resumen):
        """Bastidores de cada familia, huecos libres y camiones de la jornada."""
        self.tabla.clear()
        with self.tabla:

            def fila(valores, estilo):
                with ui.HStack(height=20):
                    for (_, ancho), v in zip(EXISTENCIAS, valores, strict=True):
                        ui.Label(str(v), name=estilo, width=ancho)

            fila([titulo for titulo, _ in EXISTENCIAS], "tenue")
            for familia in resumen["familias"]:
                fila(familia, "")
            for almacen, libres, huecos in resumen["libres"]:
                ui.Label(f"{almacen}: {libres} huecos libres de {huecos}", height=20)
            if resumen["aviso"]:
                ui.Label(resumen["aviso"], height=20, name="aviso")
            for id_, estado, cita in resumen["camiones"]:
                with ui.ZStack(height=22):
                    ui.Rectangle(
                        name="fila",
                        mouse_pressed_fn=lambda *_, i=id_: self.s.elegir_objeto(["camion", i]),
                    )
                    with ui.HStack():
                        ui.Label(id_, width=EXISTENCIAS[0][1])
                        ui.Label(f"Cita {cita}", name="tenue", width=EXISTENCIAS[1][1])
                        ui.Label(estado)

    def _estados(self, estados):
        if estados == self.ultimos:
            return
        self.ultimos = estados
        nombres, alertas = self.s.turno["estados"], self.s.turno["alertas"]
        for f, estado in zip(self.filas, estados, strict=True):
            if f["estado"] == estado:
                continue
            f["estado"] = estado
            self._pintar(f["forma"], estado)
            f["dato"].text = nombres[estado].split(" ")[0] if estado in alertas else f["bloque"]
            f["dato"].name = "" if estado in alertas else "tenue"
        self.n_alertas.text = str(sum(e in alertas for e in estados))
        for k, cuenta in self.cuentas.items():
            cuenta.text = str(estados.count(k))
        for seccion in self.secciones:
            n = sum(estados[i] in alertas for i in seccion["indices"])
            seccion["alertas"].text = f"{n} en alerta  " if n else ""
        if self.solo_alertas.model.as_bool or self.filtrado:
            self._filtrar()
        for r in self.etiquetas:
            suyos = {estados[i] for i in r["ids"]}
            peor = next((k for k in alertas if k in suyos), None)
            if peor == r["peor"]:
                continue
            r["peor"] = peor
            r["fondo"].visible = r["marca"].visible = bool(peor)
            r["label"].size = 13 if peor else 11
            r["label"].color = self.estilo["Label"]["color"] if peor else ui.color("#17242bb0")
            if peor:
                r["label"].text = "    " + r["texto"]
                r["marca"].color = tono(self.s.turno["colores"][peor])
            else:
                r["label"].text = r["texto"]

    def _rellenar(self, ficha):
        self._pintar(self.forma, ficha["forma"])
        self.nombre.text, self.equipo.text = ficha["nombre"], ficha["equipo"]
        self.estado.text = ficha["estado"]
        self.sub.text, self.ciclo.text = ficha["titulo"], ficha["ciclo"]
        self.datos.clear()
        with self.datos:
            for titulo, valor in ficha["datos"]:
                with ui.HStack(height=20):
                    ui.Label(titulo, name="tenue", width=78)
                    ui.Label(valor or "–", elided_text=True, tooltip=valor)
        self.fases.clear()
        with self.fases:
            for f in ficha["filas"]:
                with ui.ZStack(height=28):
                    fondo = ui.Rectangle(
                        name="fila", mouse_pressed_fn=lambda *_, t=f["t"]: self.s.saltar(t)
                    )
                    fondo.selected = f["actual"]
                    with ui.HStack(spacing=12):
                        ui.Label(reloj(f["t"] + self.s.turno["origen_s"]), name="tenue", width=0)
                        ui.Label(f["texto"], elided_text=True, tooltip=f["texto"])
                if f["actual"]:
                    fondo.scroll_here_y(0.5)

    # Acciones
    def _filtrar(self):
        texto = self.buscador.model.as_string
        self.pista_busqueda.visible = not texto
        palabras, solo = llano(texto).split(), self.solo_alertas.model.as_bool
        visibles = 0
        filtra = bool(palabras or solo or self.filtrado)
        for seccion in self.secciones:
            n = 0
            for i in seccion["indices"]:
                f = self.filas[i]
                cumple = (
                    all(p in f["texto"] for p in palabras)
                    and (not solo or f["estado"] in self.s.turno["alertas"])
                    and self.filtrado in (None, f["estado"])
                )
                # Al buscar se ven también los puestos de las líneas plegadas.
                f["caja"].visible = cumple and (filtra or seccion["abierta"])
                n += cumple
            seccion["marco"].visible = n > 0
            visibles += n
        self.vacio.visible = not visibles
        self.vacio.text = (
            "Sin alertas a esta hora"
            if solo and not texto and not self.filtrado
            else "Ningún puesto coincide"
        )

    def _buscado(self, modelo):
        """Intro elige el primer puesto y Escape borra la búsqueda. Salir del campo de otro modo la conserva."""
        self.escribiendo = False
        tecla = carb.input.KeyboardInput
        if self.apretada(tecla.ESCAPE):
            modelo.as_string = ""
        elif modelo.as_string and (self.apretada(tecla.ENTER) or self.apretada(tecla.NUMPAD_ENTER)):
            primera = next(
                (
                    i
                    for seccion in self.secciones
                    for i in seccion["indices"]
                    if self.filas[i]["caja"].visible
                ),
                None,
            )
            if primera is not None:
                self.s.elegir(primera)

    def apretada(self, tecla):
        return self.entrada.get_keyboard_value(self.teclado, tecla)

    def _rueda(self, entrada):
        evento = entrada.event
        # En SCROLL las coordenadas del evento pueden contener el delta de la rueda.
        if (
            evento.type == carb.input.MouseEventType.SCROLL
            and not self.redimensionando
            and self._en_lienzo(self.entrada.get_mouse_coords_pixel(self.raton))
        ):
            self.s.zoom(evento.scrollDelta[1])
        return True

    def _raton(self, _):
        """Elige la máquina pulsada al soltar el botón, salvo si se ha arrastrado, que gira la cámara,
        o si había un botón encima. Se sondea porque Kit se queda con los eventos del ratón."""
        self.cabecera.buscador.sondear()
        antes, self.apretado = (
            self.apretado,
            self.entrada.get_mouse_value(self.raton, carb.input.MouseInput.LEFT_BUTTON),
        )
        punto = self.entrada.get_mouse_coords_pixel(self.raton)
        for panel, (borde, tirador) in self.tiradores.items():
            tirador.visible = (
                panel == self.redimensionando[0]
                if self.redimensionando
                else self.desplegado(panel) and self.dentro(borde, punto)
            )
            if tirador.visible:
                imgui.acquire_imgui().set_mouse_cursor(imgui.MouseCursor.RESIZE_EW)
        if self.redimensionando:
            nombre, inicio, anterior = self.redimensionando
            self.tocada = None
            if not self.apretado or self.grabando:
                self.redimensionando = None
                return
            ancho = ui.Workspace.get_main_window_width()
            delta = (punto[0] - inicio) / ui.Workspace.get_dpi_scale()
            medida = (
                max(192, anterior + delta) if nombre == "Puestos" else max(220, anterior - delta)
            )
            medida = min(round(medida), int(ancho * 0.32))
            if medida == self.anchos[nombre]:
                return
            self.anchos[nombre] = medida
            self.recolocar()
            return
        self.arrastra = self.arrastra and bool(self.apretado)
        if self.s.ocupado:
            self.tocada = None
            self.en_lienzo = False
        if self.apretado:
            if not antes:
                self.pulsado, self.tocada = punto, None
                self.girando = False
                self.en_lienzo = not self.s.ocupado and self._en_lienzo(punto)
            elif self.en_lienzo and not self.s.ocupado:
                origen = self.soltado if self.girando else self.pulsado
                dx, dy = punto[0] - origen[0], punto[1] - origen[1]
                if (dx or dy) and (self.girando or max(abs(dx), abs(dy)) > PULSO_PX):
                    self.girando = True
                    escala = 0.005 / ui.Workspace.get_dpi_scale()
                    self.s.girar(dx * escala, dy * escala)
            self.soltado = punto
        elif antes:
            ruta, self.tocada = self.tocada, None
            if self.en_lienzo and not self.girando:
                self._pulsar(ruta, *(v / ui.Workspace.get_dpi_scale() for v in self.pulsado))

    @staticmethod
    def dentro(w, punto):
        x, y = (v / ui.Workspace.get_dpi_scale() for v in punto)
        return (
            w.visible
            and 0 <= x - w.screen_position_x <= w.computed_width
            and 0 <= y - w.screen_position_y <= w.computed_height
        )

    def _en_lienzo(self, punto):
        if self.cabecera.desplegado or self.resultados.visible or self.campanas.visible:
            return False
        return self.dentro(self.marco, punto) and not any(
            self.dentro(w, punto) for w in (self.detener, self.existencias)
        )

    def _pulsar(self, ruta, x, y):
        """Lee del dibujo el punto pulsado, que dice qué bastidor es entre los que comparten elemento."""
        marco, api = self.marco, self.visor.viewport_api
        ndc = (
            2 * (x - marco.screen_position_x) / marco.computed_width - 1,
            1 - 2 * (y - marco.screen_position_y) / marco.computed_height,
        )
        pixel, dentro = api.map_ndc_to_texture_pixel(ndc)
        if dentro:
            turno = self.s.turno

            def elegir(prim, punto, *_):
                if (prim or ruta) and punto is not None and turno is self.s.turno:
                    self.lanzar(self.s.elegir_punto(str(prim or ruta), list(punto)[:3]))

            api.request_query(pixel, elegir, query_name="plantasim")

    def _elegido(self, _):
        seleccion = omni.usd.get_context().get_selection()
        rutas = seleccion.get_selected_prim_paths()
        if rutas:
            seleccion.clear_selected_prim_paths()
            self.tocada = rutas[0]

    def _alternar(self):
        self.s.reproducir(self.s.pausa)

    def _pulsar_pista(self, x, boton):
        if boton != 0:
            return
        parte = (x - self.barra.screen_position_x) / max(self.barra.computed_width, 1)
        for b in reversed(getattr(self, "barras", ())):
            if b["k"] != "libre" and b["a"] <= parte < b["b"]:
                self.s.saltar(b["t"])
                self.arrastra = True
                return
        self._arrastrar(x, True)

    def _arrastrar(self, x, activo):
        self.arrastra = activo
        if activo:
            turno, ancho = self.s.turno, self.barra.computed_width
            parte = (x - self.barra.screen_position_x) / ancho
            self.s.mover(turno["inicio_s"] + parte * (turno["fin_s"] - turno["inicio_s"]))

    def _averias(self):
        paradas, t = self.s.turno["averias"], self.s.t
        return (
            next((a for a in reversed(paradas) if a["t"] < t - 0.5), None),
            next((a for a in paradas if a["t"] > t + 0.5), None),
        )

    def _acercar(self):
        # El panel taparía lo que se quiere ver. Vuelve al cambiar de vista.
        self.existencias.visible = False
        self.lanzar(self.s.acercar())

    def _salto(self, siguiente):
        """Avería de cualquier puesto o, con un bastidor o un camión elegido, otro momento de su historia."""
        saltos = self.s.cuadro["saltos"]
        destino = (saltos or self._averias())[siguiente]
        if destino is None:
            return
        if saltos:
            self.s.saltar(destino)
        else:
            self._ir(destino)

    def _ir(self, averia):
        self.s.elegir(averia["i"])
        self.s.saltar(averia["t"])

    def _tecla(self, evento):
        tecla, tipo = carb.input.KeyboardInput, carb.input.KeyboardEventType
        if self.escribiendo or self.s.ocupado:
            return True
        if (
            evento.input == tecla.B
            and evento.modifiers & carb.input.KEYBOARD_MODIFIER_FLAG_CONTROL
            and not evento.modifiers & carb.input.KEYBOARD_MODIFIER_FLAG_ALT
        ):
            if evento.type == tipo.KEY_PRESS:
                self.panel("Puestos")
            return True
        # La tecla de la barra depende del teclado. El carácter, no.
        if evento.type == tipo.CHAR and evento.input == "/":
            if not self.desplegado("Puestos"):
                self.panel("Puestos")
            self.buscador.focus_keyboard()
        if evento.type == tipo.CHAR and evento.input in ("s", "S"):
            self.cabecera.buscador.abrir()
        if evento.type not in (tipo.KEY_PRESS, tipo.KEY_REPEAT) or evento.modifiers & (
            carb.input.KEYBOARD_MODIFIER_FLAG_CONTROL | carb.input.KEYBOARD_MODIFIER_FLAG_ALT
        ):
            return True
        paso = (1 if self.s.modo == "pieza" else 60) * (
            10 if evento.modifiers & carb.input.KEYBOARD_MODIFIER_FLAG_SHIFT else 1
        )
        if evento.input == tecla.SPACE:
            if evento.type == tipo.KEY_PRESS:
                self._alternar()
        elif evento.input == tecla.LEFT:
            self.s.mover(self.s.t - paso)
        elif evento.input == tecla.RIGHT:
            self.s.mover(self.s.t + paso)
        return True

    def tema(self, oscuro):
        self.oscuro = oscuro
        self.estilo = estilo(oscuro)
        for ventana in (*self.ventanas.values(), self.caso, self.lista_contactos):
            if ventana:
                ventana.frame.set_style(self.estilo)
        self.marco.set_style(self.estilo)
        self.cabecera.marcar()
        for r in self.etiquetas:
            r["fondo"].color = self.estilo["Rectangle::fondo"]["background_color"]
            if r["peor"]:
                r["label"].color = self.estilo["Label"]["color"]
        self.resultados.refrescar_tema()
        self.campanas.refrescar_tema()

    def retroceso(self, maniobra):
        self.s.saltar(maniobra["t"])
        self.s.ver("plano", muelle=maniobra["puerta"])

    def hora(self, t):
        return reloj(t + self.s.turno["origen_s"])

    async def copiar(self):
        omni.kit.clipboard.copy(self.s.turno["ejecucion"])
        self.avisar("Código de ejecución copiado")

    async def contactos(self):
        """Busca contactos en el tramo que empieza ahora y los deja en una lista que lleva a cada uno."""
        s = self.s
        # PhysX tiene una sola escena activa, así que una revisión nueva espera a que se cierre la anterior.
        previa, self.revision = self.revision, asyncio.current_task()
        if previa:
            self._dejar_contactos(previa)
            await asyncio.wait({previa})
        s.reproducir(False)
        desde, origen = s.t, s.turno["origen_s"]
        v = self.lista_contactos = ui.Window(
            "Contactos", width=470, height=400, flags=ui.WINDOW_FLAGS_NO_DOCKING
        )
        v.set_visibility_changed_fn(lambda visible, t=self.revision: visible or t.cancel())
        v.frame.set_style(self.estilo)
        with v.frame, ui.ZStack():
            ui.Rectangle(name="fondo")
            with ui.HStack():
                ui.Spacer(width=12)
                with ui.VStack(spacing=6):
                    ui.Spacer(height=4)
                    estado = ui.Label("Preparando el tramo", height=20)
                    ui.Label(
                        "Volúmenes simplificados y trayectorias ilustrativas. No acredita holguras ni seguridad.",
                        name="tenue",
                        word_wrap=True,
                        height=36,
                    )
                    with ui.ScrollingFrame():
                        lista = ui.VStack(height=0)
                ui.Spacer(width=12)

        def ir(contacto):
            self.existencias.visible = False
            self.lanzar(s.ir_a_contacto(contacto))

        def avance(parte):
            estado.text = f"Revisando, {parte:.0%}"

        vistos = await s.revisar_contactos(desde, avance)
        tramo = (
            f"{reloj(desde + origen)} y {reloj(min(s.turno['fin_s'], desde + TRAMO_S) + origen)}"
        )
        estado.text = f"{len(vistos)} contactos entre {tramo}"
        with lista:
            for c in vistos:
                with ui.ZStack(height=24):
                    ui.Rectangle(
                        name="fila",
                        mouse_pressed_fn=lambda *_, c=c: ir(c),
                    )
                    with ui.HStack(spacing=12):
                        ui.Label(reloj(c["t"] + origen), name="tenue", width=0)
                        ui.Label(
                            " y ".join(c["que"]).replace("Retractil", "Retráctil"), elided_text=True
                        )
                        ui.Label(f"{c['hasta'] - c['t']:.0f} s", name="tenue", width=0)

    def _dejar_contactos(self, tarea):
        tarea.cancel()
        if self.lista_contactos:
            self.lista_contactos.destroy()
            self.lista_contactos = None

    async def abrir(self):
        ruta = elegir(False, "", "*.gz")
        if ruta:
            await self.s.abrir(ruta)

    async def comparar(self):
        ruta = elegir(False, "", "*.gz")
        if ruta:
            diferencia = await self.s.gemelo.pedir("comparar", archivo=ruta)
            if diferencia["b"] == self.s.turno["ejecucion"]:
                self.diferencia = diferencia
                if self.s.aerea and not self.s.abierta:
                    self.s.alternar_cubierta()
                self.selector_mapa.get_item_value_model().as_int = 4
                self._mapa()
                self.avisar(f"B {diferencia['b']} menos A {diferencia['a']}")

    async def guardar_turno(self):
        origen = Path(self.s.archivo)
        ruta = elegir(True, origen.name, "*.gz")
        if ruta:
            Path(ruta).write_bytes(origen.read_bytes())

    async def balance(self):
        csv = (await self.s.gemelo.pedir("balance"))["csv"]
        ruta = elegir(True, "balance-turno.csv", "*.csv")
        if ruta:
            Path(ruta).write_text(csv, "utf-8")

    async def guardar_escena(self):
        ruta = elegir(True, f"PlantaSim-{self.s.cuadro['hora'].replace(':', '')}.usdc", "*.usdc")
        if ruta:
            await self.s.exportar(ruta)

    async def imagen(self):
        ruta = elegir(True, "PlantaSim.png", "*.png")
        if ruta:
            await guardar_imagen(ruta)

    async def presentacion(self):
        ruta = elegir(True, "PlantaSim.png", "*.png")
        s = self.s
        if not ruta or s.ocupado:
            return
        s.reproducir(False)
        self._habilitar(False)
        try:
            await s.vaciar()
            await s.dibujar(s.t)
            await guardar_presentacion(ruta)
        finally:
            self._habilitar(True)

    async def video(self):
        ruta = elegir(True, "PlantaSim.mp4", "*.mp4")
        if not ruta:
            return
        s = self.s
        s.reproducir(False)
        self._grabando(True)
        try:
            await grabar(s, ruta, s.velocidad, lambda _: self.grabando)
            self.avisar("Vídeo guardado")
        finally:
            self._grabando(False)
            s.mover(s.t)

    def _grabando(self, activo):
        """Mientras se graba solo se puede detener la grabación o mover la cámara."""
        self.grabando = self.detener.visible = activo
        self._habilitar(not activo)

    def _habilitar(self, activo):
        self.s.ocupado = not activo
        self.cabecera.habilitar(activo)
        for w in (v.frame for n, v in self.ventanas.items() if n != "Cabecera"):
            w.enabled = activo

    def dialogo(self):
        s = self.s
        s.reproducir(False)
        if self.caso:
            self.caso.destroy()
        centros = [p for p in s.turno["puestos"] if p["elegible"]]
        elegido = s.turno["puestos"][s.seleccion]
        self.caso = ui.Window(
            "Simular la jornada" if s.turno["jornada"] else "Simular el segundo turno",
            width=530,
            height=510,
            flags=ui.WINDOW_FLAGS_MODAL
            | ui.WINDOW_FLAGS_NO_RESIZE
            | ui.WINDOW_FLAGS_NO_SCROLLBAR
            | ui.WINDOW_FLAGS_NO_CLOSE
            | ui.WINDOW_FLAGS_NO_DOCKING,
        )
        self.caso.frame.set_style(self.estilo)
        self.escribiendo = True
        self.caso.set_visibility_changed_fn(
            lambda visible: visible or setattr(self, "escribiendo", False)
        )
        with self.caso.frame, ui.ZStack():
            ui.Rectangle(name="fondo")
            with ui.HStack():
                ui.Spacer(width=20)
                with ui.VStack(spacing=10):
                    ui.Spacer(height=8)

                    def campo(texto):
                        fila = ui.HStack(height=30)
                        with fila:
                            ui.Label(texto, width=180)
                        return fila

                    with campo("Escenario"):
                        tipo = ui.ComboBox(
                            0, "Referencia reproducible", "Avería explícita", "A996_base"
                        ).model
                    ui.Label("Laboratorio y mantenimiento conservan sus semillas.", height=22)
                    campos = []
                    for familia in ("CIG", "CUL", "TAP"):
                        with campo(f"{familia} · segundos/pieza"):
                            valor = ui.StringField().model
                            valor.as_string = str(
                                (s.turno.get("intervalos") or {}).get(familia, s.turno["nominal"])
                            )
                            campos.append(valor)
                    averia = ui.VStack(height=0, spacing=10, enabled=False)
                    with averia:
                        with campo("Máquina"):
                            centro = ui.ComboBox(
                                centros.index(elegido) if elegido in centros else 0,
                                *(p["nombre"] for p in centros),
                            ).model
                        with campo("Hora del fallo"):
                            cuando = ui.StringField().model
                            cuando.as_string = reloj(
                                min(s.turno["fin_s"] - 1, s.t) + s.turno["origen_s"]
                            )
                        with campo("Reparación en segundos"):
                            reparacion = ui.IntField().model
                            reparacion.as_int = 1800
                    tipo.add_item_changed_fn(
                        lambda m, _: setattr(
                            averia, "enabled", m.get_item_value_model().as_int == 1
                        )
                    )
                    aviso = ui.Label("", name="tenue", word_wrap=True)
                    with ui.HStack(height=34, spacing=8):
                        ui.Spacer()
                        cancelar = ui.Button(
                            "Cancelar",
                            width=0,
                            clicked_fn=lambda: setattr(self.caso, "visible", False),
                        )
                        boton = ui.Button("Simular", name="principal", width=90)
                    ui.Spacer(height=10)
                ui.Spacer(width=20)

        async def calcular():
            fallo = ()
            if tipo.get_item_value_model().as_int == 1:
                try:
                    h, m, seg = (int(x) for x in (cuando.as_string + ":0").split(":")[:3])
                except ValueError:
                    aviso.text = "Escribe la hora como 10:30:00"
                    return
                inicio, fin, origen = (s.turno[k] for k in ("inicio_s", "fin_s", "origen_s"))
                # La hora puede ser del día siguiente al que empieza la jornada.
                hora = inicio + (h * 3600 + m * 60 + seg - inicio - origen) % DIA_S
                dura = reparacion.as_int
                if not (0 <= h < 24 and 0 <= m < 60 and 0 <= seg < 60) or hora >= fin:
                    aviso.text = f"La hora debe estar entre {reloj(inicio + origen)} y {reloj(fin + origen - 1)}"
                    return
                if not 1 <= dura <= REPARACION_MAX_S:
                    aviso.text = f"La reparación debe durar entre 1 y {REPARACION_MAX_S} segundos"
                    return
                puesto = centros[centro.get_item_value_model().as_int]
                fallo = (puesto["recurso"], puesto["unidad"], int(hora), dura)
            try:
                pasos = [float(v.as_string.replace(",", ".")) for v in campos]
                if not all(0 < t < float("inf") for t in pasos):
                    raise ValueError
            except ValueError:
                aviso.text = "Introduce segundos por pieza positivos en las tres familias."
                return
            boton.enabled = False
            aviso.text = "Iniciando el motor"

            def progreso(texto):
                aviso.text = texto
                if texto == "Abriendo":
                    cancelar.enabled = False

            tarea = asyncio.create_task(
                s.simular(fallo, tipo.get_item_value_model().as_int == 2, pasos, progreso)
            )
            cancelar.set_clicked_fn(tarea.cancel)
            try:
                await tarea
                self.caso.visible = False
            except asyncio.CancelledError:
                aviso.text = "Simulación cancelada"
            except (ValueError, OSError) as error:
                aviso.text = str(error)
            finally:
                cancelar.set_clicked_fn(lambda: setattr(self.caso, "visible", False))
                boton.enabled = cancelar.enabled = True

        boton.set_clicked_fn(lambda: self.lanzar(calcular()))

    def cerrar(self):
        for t in self.tareas:
            t.cancel()
        self.entrada.unsubscribe_to_input_events(self.rueda)
        self.entrada.unsubscribe_to_keyboard_events(self.teclado, self.teclas)
        self.sondeo = self.eleccion = self.tamano = None
        self.cabecera.cerrar()
        for v in (*self.ventanas.values(), self.caso, self.lista_contactos):
            if v:
                v.destroy()
