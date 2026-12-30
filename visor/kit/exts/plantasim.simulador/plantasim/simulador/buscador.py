"""Buscador de órdenes de la cinta y del menú Archivo, para usarlas desde el teclado."""

import unicodedata

import carb.input
import omni.kit.app
from omni import ui

TECLA = carb.input.KeyboardInput
PASO = {TECLA.UP: -1, TECLA.DOWN: 1}
TECLAS = (*PASO, TECLA.ENTER, TECLA.NUMPAD_ENTER, TECLA.ESCAPE)
ANCHO_PX, ALTO_PX, FILA_PX = 520, 400, 32


def llano(texto):
    return unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode().lower()


def coincidencias(ordenes, texto):
    """Órdenes con todas las palabras escritas. Primero, las que empiezan así y las que las llevan en el nombre."""
    texto = llano(texto).strip()
    palabras = texto.split()

    def puesto(orden):
        nombre = llano(orden["texto"])
        return not nombre.startswith(texto), not all(p in nombre for p in palabras)

    cumplen = (o for o in ordenes if all(p in llano(" ".join(o["busca"])) for p in palabras))
    return sorted(cumplen, key=puesto)


class Buscador:
    def __init__(self, interfaz, ordenes, icono):
        self.i, self.ordenes, self.icono = interfaz, ordenes, icono
        self.ventana = None
        self.apretadas = set()

    @property
    def abierto(self):
        return bool(self.ventana and self.ventana.visible)

    def abrir(self):
        if not self.abierto:
            self.i.lanzar(self._abrir())

    async def _abrir(self):
        # La ventana no se puede crear mientras se dibuja el botón que la abre.
        cuadro = omni.kit.app.get_app().next_update_async
        await cuadro()
        self.cerrar()
        self.todas = self.ordenes()
        ancho = ui.Workspace.get_main_window_width()
        self.ventana = ui.Window(
            "Buscar una orden",
            width=ANCHO_PX,
            height=ALTO_PX,
            padding_x=0,
            padding_y=0,
            position_x=(ancho - ANCHO_PX) / 2,
            position_y=self.i.cabecera.alto + 20,
            flags=ui.WINDOW_FLAGS_POPUP
            | ui.WINDOW_FLAGS_NO_TITLE_BAR
            | ui.WINDOW_FLAGS_NO_RESIZE
            | ui.WINDOW_FLAGS_NO_MOVE
            | ui.WINDOW_FLAGS_NO_SCROLLBAR,
        )
        self.i.escribiendo = True
        self.ventana.set_visibility_changed_fn(
            lambda visible: visible or setattr(self.i, "escribiendo", False)
        )
        self.ventana.frame.set_style(self.i.estilo)
        with self.ventana.frame, ui.ZStack():
            ui.Rectangle(name="menu")
            with ui.VStack():
                ui.Spacer(height=10)
                with ui.HStack(height=34):
                    ui.Spacer(width=10)
                    with ui.ZStack():
                        self.campo = ui.StringField()
                        self.pista = ui.Label("  Buscar una orden", name="tenue")
                    ui.Spacer(width=10)
                ui.Spacer(height=8)
                with ui.ScrollingFrame(
                    horizontal_scrollbar_policy=ui.ScrollBarPolicy.SCROLLBAR_ALWAYS_OFF
                ):
                    self.lista = ui.VStack(height=0)
                ui.Spacer(height=6)
        self.campo.model.add_value_changed_fn(lambda _: self._filtrar())
        self._filtrar()
        # Hasta que se dibuja, el campo no recibe el teclado.
        await cuadro()
        await cuadro()
        self.campo.focus_keyboard()

    def _filtrar(self):
        texto = self.campo.model.as_string
        self.pista.visible = not texto
        self.vistas, self.fondos = coincidencias(self.todas, texto), []
        self.lista.clear()
        with self.lista:
            for o in self.vistas:
                with ui.ZStack(height=FILA_PX):
                    self.fondos.append(
                        ui.Rectangle(
                            name="fila",
                            tooltip=o["ayuda"],
                            mouse_released_fn=lambda *_, o=o: self._usar(o),
                        )
                    )
                    with ui.HStack(spacing=12):
                        ui.Spacer(width=2)
                        with ui.VStack(width=18):
                            ui.Spacer()
                            ui.Image(self.icono(o["dibujo"]), width=18, height=18, name="menu")
                            ui.Spacer()
                        ui.Label(o["texto"], name="" if o["usable"] else "tenue")
                        ui.Label(
                            o["lugar"] if o["usable"] else "No disponible en esta vista",
                            name="tenue",
                            width=0,
                        )
                        ui.Spacer(width=6)
            if not self.vistas:
                ui.Label(
                    "Ninguna orden coincide",
                    name="tenue",
                    height=FILA_PX,
                    style={"margin_width": 14},
                )
        self.elegida = 0
        self._marcar()

    def _marcar(self):
        for k, fondo in enumerate(self.fondos):
            fondo.selected = k == self.elegida

    def sondear(self):
        """Mira en cada cuadro las teclas que Kit no comunica mientras se escribe en el campo."""
        antes = self.apretadas
        self.apretadas = {k for k in TECLAS if self.i.apretada(k)} if self.abierto else set()
        for k in self.apretadas - antes:
            if k == TECLA.ESCAPE:
                self.ventana.visible = False
            elif self.vistas and k in PASO:
                self.elegida = (self.elegida + PASO[k]) % len(self.vistas)
                self._marcar()
                self.fondos[self.elegida].scroll_here_y(0.5)
            elif self.vistas:
                self._usar(self.vistas[self.elegida])

    def _usar(self, orden):
        if orden["usable"]:
            self.ventana.visible = False
            orden["usar"]()
        else:
            self.campo.focus_keyboard()  # Intro y el ratón se lo quitan

    def cerrar(self):
        if self.ventana:
            self.ventana.destroy()
