"""Pestaña Análisis: resumen de familias, energía, Gantt interactivo, gráficas y balance de puestos."""

from functools import partial
from pathlib import Path

from omni import ui

from .archivos import elegir
from .graficos import VISTAS_TURNO, como_rgba, dibujar_turno

COLUMNAS = (("Máquinas", 60), ("Trabajando", 76), ("Cola media", 76), ("", 96))
NOMBRE_PX, FILA_PX = 164, 28
ANCHO_GRAFICA, ALTO_GRAFICA = 1160, 320
VISTAS_CORTAS = ("Paso medio (min)", "Capacidad (%)", "Cola horaria")


def numero(v):
    return f"{v:.1f}".replace(".", ",")


NOMBRES = {
    "automatico": "Automático",
    "manual": "Manual",
    "preparacion": "Preparación y herramienta",
    "esperas_personal": "Espera de personal",
    "bloqueos": "Bloqueo de salida",
    "reparacion": "Reparación",
    "espera_mantenimiento": "Espera de mantenimiento",
    "programada": "Parada programada",
    "libre": "Libre sin causa determinada",
    "misiones": "Transporte",
    "colas": "Cola",
    "laboratorio": "Laboratorio",
    "esperas_transporte": "Espera de transporte",
    "esperas_destino": "Espera en destino",
    "retenciones": "Retención",
    "incidentes": "Incidentes",
}


def desglose(tiempos):
    if not tiempos:
        return "No disponible"
    return "\n".join(
        f"{nombre} · {numero(tiempos.get(k, 0) / 60)} min"
        for k, nombre in NOMBRES.items()
        if k in tiempos
    )


class Resultados:
    def __init__(self, interfaz):
        self.i, self.s = interfaz, interfaz.s
        self.por_carga = False
        self.seccion = "resumen"
        self.datos = self.turno = None
        self.abiertos = set()
        self.puestos = {}
        self.vista_grafica = 0
        self.imagen_grafica = None
        self.proveedor_grafica = None
        self.botones_vista = []

    @property
    def visible(self):
        return self.marco.visible

    def construir(self):
        self.marco = ui.ZStack(visible=False, content_clipping=True)
        with self.marco:
            ui.Rectangle(name="fondo")
            with ui.ScrollingFrame(
                horizontal_scrollbar_policy=ui.ScrollBarPolicy.SCROLLBAR_ALWAYS_OFF
            ):
                self.cuerpo = ui.HStack(height=0)

    def mostrar(self, visible):
        self.marco.visible = visible
        if visible and self.turno is not self.s.turno:
            self.turno = self.s.turno
            self.cuerpo.clear()
            self.i.lanzar(self._cargar())
        elif visible and self.datos:
            self._pintar_grafica()

    def ver_seccion(self, seccion):
        self.seccion = seccion
        self.i.cabecera.marcar()
        self._rellenar()

    async def _cargar(self):
        self.datos = await self.s.gemelo.pedir("resultados")
        self._rellenar()

    def ordenar(self, por_carga):
        self.por_carga = por_carga
        if self.seccion != "puestos":
            self.seccion = "puestos"
        self.i.cabecera.marcar()
        self._rellenar()

    async def guardar(self):
        csv = (await self.s.gemelo.pedir("tabla"))["csv"]
        ruta = elegir(True, "reparto-puestos.csv", "*.csv")
        if ruta:
            Path(ruta).write_text(csv, "utf-8-sig")

    def _rellenar(self):
        if not self.datos:
            return
        self.cuerpo.clear()
        self.proveedor_grafica = None
        self.botones_vista = []
        turno = self.s.turno
        subtitulo = " · ".join(
            p
            for p in (
                turno.get("titulo"),
                turno.get("escenario"),
                f"Ejecución {turno['ejecucion']}",
            )
            if p
        )
        with self.cuerpo:
            ui.Spacer(width=24)
            with ui.VStack(height=0, spacing=14):
                ui.Spacer(height=12)
                with ui.HStack(height=28, spacing=12):
                    ui.Label("Análisis de la ejecución", name="titulo", width=0)
                    ui.Label(subtitulo, name="tenue", elided_text=True)
                if self.seccion == "resumen":
                    self._bloque_familias()
                    self._bloque_energia()
                    if self.datos["recursos"]:
                        self._bloque_gantt()
                    self._bloque_grafica()
                elif self.seccion == "graficas":
                    self._bloque_grafica()
                    if self.datos["recursos"]:
                        self._bloque_gantt()
                else:
                    self._bloque_puestos()
                ui.Spacer(height=16)
            ui.Spacer(width=24)

    def _bloque_familias(self):
        with ui.HStack(height=0, spacing=14):
            for f in self.datos["familias"]:
                with ui.ZStack(height=0):
                    ui.Rectangle(name="tarjeta")
                    with ui.HStack(height=0):
                        ui.Spacer(width=14)
                        with ui.VStack(height=0, spacing=3):
                            ui.Spacer(height=10)
                            with ui.HStack(height=24):
                                ui.Label(
                                    f["nombre"],
                                    name="grupo",
                                    width=0,
                                    tooltip=desglose(f["tiempos"]),
                                )
                                ui.Spacer()
                                ui.Label(
                                    "Paso · detalle",
                                    name="acento",
                                    width=0,
                                    tooltip=desglose(f.get("paso")),
                                )
                            with ui.HStack(height=30, spacing=6):
                                ui.Label(str(f["acabadas"]), name="cifra", width=0)
                                ui.Label("acabadas conformes", name="tenue")
                            ui.Rectangle(height=1, name="raya")
                            ui.Spacer(height=2)
                            for titulo, valor in f["datos"]:
                                with ui.HStack(height=20):
                                    ui.Label(titulo, name="tenue", width=96)
                                    ui.Label(
                                        valor,
                                        elided_text=True,
                                        tooltip=valor,
                                        alignment=ui.Alignment.RIGHT_CENTER,
                                    )
                            ui.Spacer(height=10)
                        ui.Spacer(width=14)

    def _bloque_energia(self):
        energia = self.datos.get("energia")
        if not energia:
            return
        bandas = energia["bandas"]

        def rango(k):
            valores = [bandas[b][k] for b in ("inferior", "superior")]
            return "–" if None in valores else " – ".join(numero(v) for v in valores)

        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=4):
                    ui.Spacer(height=10)
                    with ui.HStack(height=24, spacing=16):
                        ui.Label("Energía parcial estimada", name="grupo", width=0)
                        ui.Label(f"{rango('kwh')} kWh", name="cifra_sm", width=0)
                        ui.Label(
                            f"{rango('kwh_por_conforme')} kWh / pieza conforme",
                            name="acento",
                            width=0,
                        )
                        ui.Spacer()
                    ui.Label(energia["criterio"], name="tenue", word_wrap=True)
                    ui.Spacer(height=10)
                ui.Spacer(width=14)

    def _bloque_gantt(self):
        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=8):
                    ui.Spacer(height=10)
                    with ui.HStack(height=28, spacing=10):
                        ui.Label(
                            "Pistas interactivas · cuello cambiante, personal y laboratorio",
                            name="grupo",
                            width=0,
                        )
                        ui.Spacer()
                        selector = ui.ComboBox(
                            0,
                            "Elegir pista…",
                            *(r["nombre"] for r in self.datos["recursos"]),
                            width=230,
                        ).model
                    self.proveedor = ui.ByteImageProvider()
                    imagen = ui.ImageWithProvider(
                        self.proveedor,
                        fill_policy=ui.IwpFillPolicy.IWP_STRETCH,
                        height=26,
                        tooltip="Pulsa una barra para ir al puesto y al instante exacto en 3D",
                    )
                    self.barras = []
                    ui.Spacer(height=8)
                ui.Spacer(width=14)

        async def cargar(indice, proveedor):
            datos = (
                await self.s.gemelo.pedir("pista", indice=indice) if indice >= 0 else {"barras": []}
            )
            if proveedor is self.proveedor and selector.get_item_value_model().as_int == indice + 1:
                self.barras = datos["barras"]
                self.i.dibujar_pista(proveedor, self.barras)

        def saltar(x, *_):
            parte = (x - imagen.screen_position_x) / max(1, imagen.computed_width)
            for b in self.barras:
                if b["a"] <= parte < b["b"]:
                    if b["i"] is None:
                        self.s.saltar(b["t"])
                        self.i.cabecera.elegir("Planta")
                        self.s.ver("metrologia")
                    else:
                        self._ir(b["i"], b["t"])
                    break

        imagen.set_mouse_pressed_fn(saltar)
        selector.add_item_changed_fn(
            lambda m, _: self.i.lanzar(cargar(m.get_item_value_model().as_int - 1, self.proveedor))
        )

    def _bloque_grafica(self):
        alto = 360 if self.seccion == "graficas" else ALTO_GRAFICA
        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=10):
                    ui.Spacer(height=10)
                    with ui.HStack(height=30, spacing=6):
                        ui.Label("Gráficas de la ventana", name="grupo", width=0)
                        ui.Spacer(width=10)
                        for idx, etiqueta in enumerate(VISTAS_CORTAS):
                            btn = ui.Button(
                                etiqueta,
                                name="segmento",
                                width=0,
                                clicked_fn=partial(self._elegir_vista, idx),
                            )
                            btn.checked = idx == self.vista_grafica
                            self.botones_vista.append(btn)
                        ui.Spacer()
                        ui.Button("Guardar PNG…", width=116, clicked_fn=self.guardar_grafica)
                    self.proveedor_grafica = ui.ByteImageProvider()
                    ui.ImageWithProvider(
                        self.proveedor_grafica,
                        height=alto,
                        fill_policy=ui.IwpFillPolicy.IWP_PRESERVE_ASPECT_FIT,
                    )
                    ui.Spacer(height=10)
                ui.Spacer(width=14)
        self._pintar_grafica()

    def _elegir_vista(self, idx):
        self.vista_grafica = idx
        for i, btn in enumerate(self.botones_vista):
            btn.checked = i == idx
        self._pintar_grafica()

    def _pintar_grafica(self):
        if not self.datos or not self.proveedor_grafica:
            return
        vista = VISTAS_TURNO[self.vista_grafica][0]
        alto = 360 if self.seccion == "graficas" else ALTO_GRAFICA
        self.imagen_grafica = dibujar_turno(
            self.datos, vista, ancho=ANCHO_GRAFICA, alto=alto, oscuro=self.i.oscuro
        )
        self.proveedor_grafica.set_data_array(como_rgba(self.imagen_grafica), [ANCHO_GRAFICA, alto])

    def _bloque_puestos(self):
        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=4):
                    ui.Spacer(height=10)
                    self._leyenda()
                    ui.Spacer(height=4)
                    with ui.HStack(height=22):
                        ui.Spacer(width=NOMBRE_PX)
                        ui.Label(
                            "Balance de capacidad (pulsa un tramo para ir al 3D)", name="tenue"
                        )
                        for titulo, ancho in COLUMNAS:
                            ui.Label(
                                titulo,
                                name="tenue",
                                width=ancho,
                                alignment=ui.Alignment.RIGHT_CENTER,
                            )
                    ui.Rectangle(height=1, name="raya")
                    for linea in dict.fromkeys(g["linea"] for g in self.datos["grupos"]):
                        self._linea(linea)
                    ui.Spacer(height=10)
                ui.Spacer(width=14)

    def refrescar_tema(self):
        self._pintar_grafica()

    def guardar_grafica(self):
        if not self.imagen_grafica:
            self.i.avisar("Abre Análisis / Resumen o Gráficas para generar la gráfica.")
            return
        vista = VISTAS_TURNO[self.vista_grafica][0]
        ruta = elegir(True, f"turno-{vista}.png", "*.png")
        if ruta:
            self.imagen_grafica.save(ruta, format="PNG")

    def _leyenda(self):
        with ui.HStack(height=22, spacing=7):
            for k in self.datos["orden"]:
                self.i.simbolo(k)
                ui.Label(self.s.turno["estados"][k], name="tenue", width=0)
                ui.Spacer(width=8)

    def _linea(self, linea):
        grupos = [g for g in self.datos["grupos"] if g["linea"] == linea]
        if self.por_carga:
            grupos.sort(key=lambda g: -g["trabajando"])
        ui.Label(linea, name="grupo", height=32)
        for g in grupos:
            datos = len(g["puestos"]), numero(g["cola"]), "Posible cuello" if g["cuello"] else ""
            recurso = g["recurso"]
            self._fila(g, datos, "Ver u ocultar sus puestos", partial(self._desplegar, recurso))
            puestos = self.puestos[recurso] = ui.VStack(height=0, visible=recurso in self.abiertos)
            with puestos:
                for p in g["puestos"]:
                    self._fila(p, ("", "", ""), "Ir a este puesto", partial(self._ir, p["i"]), 16)

    def _fila(self, x, datos, ayuda, orden, sangria=0):
        maquinas, cola, cuello = datos
        valores = maquinas, numero(100 * x["trabajando"]) + " %", cola, cuello
        with ui.ZStack(height=FILA_PX):
            ui.Rectangle(name="fila", tooltip=ayuda, mouse_pressed_fn=lambda *_: orden())
            with ui.HStack():
                ui.Spacer(width=sangria)
                ui.Label(
                    x["nombre"],
                    width=NOMBRE_PX - sangria,
                    elided_text=True,
                    tooltip=desglose(x["tiempos"]),
                )
                with ui.VStack():
                    ui.Spacer(height=7)
                    with ui.HStack():
                        for k in self.datos["orden"]:
                            self._tramo(k, x["reparto"][k], x.get("saltos", {}).get(k))
                    ui.Spacer(height=7)
                for (_, ancho), v in zip(COLUMNAS, valores, strict=True):
                    ui.Label(
                        str(v),
                        width=ancho,
                        name="cuello" if v and v == cuello else "",
                        alignment=ui.Alignment.RIGHT_CENTER,
                    )

    def _tramo(self, estado, parte, salto):
        if parte <= 0:
            return
        turno = self.s.turno
        ayuda = f"{turno['estados'][estado]}, {numero(100 * parte)} %"
        if estado == "libre":
            ui.Rectangle(width=ui.Fraction(parte), tooltip=ayuda, name="raya")
            return
        rgb = turno["colores"][estado]
        if salto:
            ayuda += " · Ir al primer intervalo"
        ui.Rectangle(
            mouse_pressed_fn=lambda *_: self._ir(salto["i"], salto["t"]) if salto else None,
            opaque_for_mouse_events=bool(salto),
            width=ui.Fraction(parte),
            tooltip=ayuda,
            style={
                "Rectangle": {
                    "background_color": ui.color(*((rgb >> n & 255) / 255 for n in (16, 8, 0)))
                }
            },
        )

    def _desplegar(self, recurso):
        self.abiertos ^= {recurso}
        self.puestos[recurso].visible = recurso in self.abiertos

    def _ir(self, i, t=None):
        self.s.elegir(i)
        if t is not None:
            self.s.saltar(t)
        self.i.cabecera.elegir("Planta")
        self.s.ver("foco")
