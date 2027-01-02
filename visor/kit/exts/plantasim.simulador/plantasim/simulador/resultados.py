"""Resultados de la jornada entera: producción y reparto del tiempo de cada grupo de máquinas."""

from functools import partial
from pathlib import Path

from omni import ui

from .archivos import elegir

COLUMNAS = (("Máquinas", 60), ("Trabajando", 76), ("Cola media", 76), ("", 96))
NOMBRE_PX, FILA_PX = 164, 28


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
        self.datos = self.turno = None
        self.abiertos = set()  # recursos con sus puestos a la vista
        self.puestos = {}

    @property
    def visible(self):
        return self.marco.visible

    def construir(self):
        # Tapa la escena, también para el ratón.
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

    async def _cargar(self):
        self.datos = await self.s.gemelo.pedir("resultados")
        self._rellenar()

    def ordenar(self, por_carga):
        self.por_carga = por_carga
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
        with self.cuerpo:
            ui.Spacer(width=20)
            with ui.VStack(height=0):
                ui.Spacer(height=16)
                with ui.HStack(height=0, spacing=20):
                    for f in self.datos["familias"]:
                        self._familia(f)
                ui.Spacer(height=20)
                energia = self.datos.get("energia")
                if energia:
                    bandas = energia["bandas"]

                    def rango(k):
                        valores = [bandas[b][k] for b in ("inferior", "superior")]
                        return "–" if None in valores else " – ".join(numero(v) for v in valores)

                    ui.Label(
                        f"Energía parcial estimada · {rango('kwh')} kWh · {rango('kwh_por_conforme')} kWh por pieza conforme",
                        height=28,
                        tooltip=energia["criterio"],
                    )
                if self.datos["recursos"]:
                    self._gantt()
                self._leyenda()
                ui.Spacer(height=6)
                with ui.HStack(height=22):
                    ui.Spacer(width=NOMBRE_PX)
                    ui.Label("Reparto del tiempo", name="tenue")
                    for titulo, ancho in COLUMNAS:
                        ui.Label(
                            titulo, name="tenue", width=ancho, alignment=ui.Alignment.RIGHT_CENTER
                        )
                for linea in dict.fromkeys(g["linea"] for g in self.datos["grupos"]):
                    self._linea(linea)
                ui.Spacer(height=16)
            ui.Spacer(width=20)

    def _gantt(self):
        with ui.HStack(height=32, spacing=8):
            selector = ui.ComboBox(
                0,
                "Personal y laboratorio",
                *(r["nombre"] for r in self.datos["recursos"]),
                width=190,
            ).model
            self.proveedor = ui.ByteImageProvider()
            imagen = ui.ImageWithProvider(
                self.proveedor,
                fill_policy=ui.IwpFillPolicy.IWP_STRETCH,
                height=24,
                tooltip="Pulsa una barra para ir al inicio de la atención o del ensayo",
            )
            self.barras = []

            async def cargar(indice, proveedor):
                datos = (
                    await self.s.gemelo.pedir("pista", indice=indice)
                    if indice >= 0
                    else {"barras": []}
                )
                if (
                    proveedor is self.proveedor
                    and selector.get_item_value_model().as_int == indice + 1
                ):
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
                lambda m, _: self.i.lanzar(
                    cargar(m.get_item_value_model().as_int - 1, self.proveedor)
                )
            )

    def _familia(self, f):
        with ui.VStack(height=0, spacing=2):
            ui.Label(f["nombre"], name="grupo", height=24, tooltip=desglose(f["tiempos"]))
            ui.Label(
                "Desglose del paso medio", name="tenue", height=18, tooltip=desglose(f.get("paso"))
            )
            with ui.HStack(height=28, spacing=6):
                ui.Label(str(f["acabadas"]), name="cifra", width=0)
                ui.Label("acabadas", name="tenue")
            for titulo, valor in f["datos"]:
                with ui.HStack(height=20):
                    ui.Label(titulo, name="tenue", width=84)
                    ui.Label(valor, elided_text=True, tooltip=valor)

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
        ui.Label(linea, name="grupo", height=34)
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
