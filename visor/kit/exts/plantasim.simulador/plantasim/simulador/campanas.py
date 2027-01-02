"""Pestaña Experimentos: comparador estadístico A/B con gráficas nativas y editor estructurado."""

from __future__ import annotations

import asyncio
import json
import tempfile
from functools import partial
from pathlib import Path

from omni import ui

from .archivos import elegir
from .gemelo import RAIZ
from .graficos import (
    CAMPOS_ESCENARIO,
    CLAVES_KPI,
    INDICADORES,
    OPCIONES_ENUM,
    PLANTILLAS_ESCENARIO,
    TITULOS,
    VISTAS_CAMPANA,
    como_rgba,
    csv_pares,
    dibujar_campana,
    validar_escenario,
    validar_informe,
)

ANCHO_GRAFICA, ALTO_GRAFICA = 1160, 380
COLUMNAS_TABLA = (
    ("Indicador", 240),
    ("Media A", 110),
    ("Media B", 110),
    ("B - A", 110),
    ("IC 95 % del cambio", 190),
)
VISTAS_CORTAS = ("Réplicas", "B - A e IC", "Distribución", "Familias 100 %", "SMORE")
GRUPOS_EDITOR = (
    (
        "Fiabilidad y variabilidad",
        "Proceso y preparación lognormales; fallo exponencial en reloj operativo y reparación lognormal.",
        ("cv_proceso", "cv_preparacion", "mttf_op_s", "mttr_s", "sigma_reparacion"),
    ),
    (
        "Personal y mantenimiento",
        "La escena 3D fija 1 mecánico, 1 electricista y 2 polivalentes; otras composiciones son numéricas.",
        ("mantenimiento", "tecnicos", "dotacion", "bajas_turnos"),
    ),
    (
        "Cadencia, calidad y herramienta",
        "Retrabajo periódico (una pieza de cada N) y campañas solo en puestos con preparación modelada.",
        ("intervalos_s", "retrabajo_cada", "herramientas", "lote_reglaje", "campanas"),
    ),
    (
        "Logística y buffers",
        "La recarga AGV es fracción temporal del trabajo; capacidades acotadas a la planta instalada.",
        ("recarga_flota_pct", "cargadores_flota", "cola_max", "retencion_max", "plazas"),
    ),
)
_CAMPOS_POR_CLAVE = {k: (etq, ej) for k, etq, ej in CAMPOS_ESCENARIO}


def _fmt(v: float) -> str:
    if abs(v) < 1e-12:
        v = 0.0
    if abs(v - round(v)) < 1e-6:
        return str(round(v))
    return f"{v:.3f}".rstrip("0").rstrip(".").replace(".", ",")


def _fmt_delta(v: float) -> str:
    texto = _fmt(v)
    return "+" + texto if v > 1e-12 else texto


class Campanas:
    """Vista de experimentos A/B integrada en PlantaSim, en sintonía con su diseño."""

    def __init__(self, interfaz):
        self.i, self.s = interfaz, interfaz.s
        self.seccion = "analisis"
        self.informe = None
        self.imagen = None
        self.escenarios = {"A": {}, "B": {"tecnicos": {"poli": 3}}}
        self.lado = "A"
        self.modo_json = False
        self.vista_idx = 0
        self.tarea = None
        self.cargado_inicial = False
        self.entradas = {}
        self.botones_vista = []
        self.sincronizando = False

    @property
    def visible(self):
        return self.marco.visible

    def construir(self):
        self.marco = ui.ZStack(visible=False, content_clipping=True)
        with self.marco:
            ui.Rectangle(name="fondo")
            with (
                ui.ScrollingFrame(
                    horizontal_scrollbar_policy=ui.ScrollBarPolicy.SCROLLBAR_ALWAYS_OFF
                ),
                ui.HStack(height=0),
            ):
                ui.Spacer(width=24)
                with ui.VStack(height=0, spacing=14):
                    ui.Spacer(height=12)
                    self._construir_cabecera_campana()
                    self.panel_analisis = ui.VStack(height=0, spacing=14)
                    with self.panel_analisis:
                        self._construir_informe()
                    self.panel_editor = ui.VStack(height=0, spacing=14, visible=False)
                    with self.panel_editor:
                        self._construir_editor()
                    ui.Spacer(height=20)
                ui.Spacer(width=24)

    def _construir_cabecera_campana(self):
        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=8):
                    ui.Spacer(height=10)
                    with ui.HStack(height=28, spacing=12):
                        ui.Label("Experimentos A/B · segundo turno", name="titulo", width=0)
                        ui.Label(
                            "Flujos aleatorios comunes sobre A996_base · semillas fijas de laboratorio y mantenimiento",
                            name="tenue",
                            elided_text=True,
                        )
                    with ui.HStack(height=32, spacing=10):
                        ui.Label("Pares", name="tenue", width=44)
                        campo_n = ui.IntField(width=64)
                        self.n_replicas = campo_n.model
                        self.n_replicas.as_int = 12
                        self._vincular_foco(self.n_replicas)
                        self.boton_ejecutar = ui.Button(
                            "Ejecutar campaña",
                            name="principal",
                            width=152,
                            clicked_fn=self.lanzar_o_cancelar,
                        )
                        ui.Button("Abrir informe…", width=124, clicked_fn=self.abrir_informe)
                        self.estado_campana = ui.Label(
                            self._resumen_ab(), name="tenue", elided_text=True
                        )
                    ui.Spacer(height=10)
                ui.Spacer(width=14)

    def _construir_informe(self):
        self.bloque_informe = ui.VStack(height=0, spacing=14, visible=False)
        with self.bloque_informe:
            self.tarjetas_kpi = ui.HStack(height=0, spacing=10)
            with ui.ZStack(height=0):
                ui.Rectangle(name="tarjeta")
                with ui.HStack(height=0):
                    ui.Spacer(width=14)
                    with ui.VStack(height=0, spacing=10):
                        ui.Spacer(height=10)
                        with ui.HStack(height=30, spacing=8):
                            ui.Label("Indicador", name="tenue", width=66)
                            self.combo_indicador_w = ui.ComboBox(
                                4, *(titulo for _, titulo in INDICADORES), width=230
                            )
                            self.combo_indicador = self.combo_indicador_w.model
                            self.combo_indicador.add_item_changed_fn(lambda *_: self._pintar())
                            ui.Spacer(width=6)
                            for idx, etiqueta in enumerate(VISTAS_CORTAS):
                                btn = ui.Button(
                                    etiqueta,
                                    name="segmento",
                                    width=0,
                                    clicked_fn=partial(self._elegir_vista, idx),
                                )
                                btn.checked = idx == self.vista_idx
                                self.botones_vista.append(btn)
                            ui.Spacer()
                            ui.Button("Guardar PNG…", width=116, clicked_fn=self.guardar_png)
                        self.proveedor = ui.ByteImageProvider()
                        ui.ImageWithProvider(
                            self.proveedor,
                            height=ALTO_GRAFICA,
                            fill_policy=ui.IwpFillPolicy.IWP_PRESERVE_ASPECT_FIT,
                        )
                        ui.Spacer(height=10)
                    ui.Spacer(width=14)

            with ui.ZStack(height=0):
                ui.Rectangle(name="tarjeta")
                with ui.HStack(height=0):
                    ui.Spacer(width=14)
                    with ui.VStack(height=0, spacing=6):
                        ui.Spacer(height=10)
                        with ui.HStack(height=24, spacing=12):
                            self.titulo_informe = ui.Label("", name="grupo", width=0)
                            self.contexto_informe = ui.Label("", name="tenue", elided_text=True)
                            ui.Spacer()
                            ui.Button("Guardar CSV…", width=116, clicked_fn=self.guardar_csv)
                        with ui.HStack(height=22):
                            for titulo, ancho in COLUMNAS_TABLA:
                                ui.Label(
                                    titulo,
                                    name="tenue",
                                    width=ancho,
                                    alignment=ui.Alignment.LEFT_CENTER
                                    if ancho == COLUMNAS_TABLA[0][1]
                                    else ui.Alignment.RIGHT_CENTER,
                                )
                        ui.Rectangle(height=1, name="raya")
                        self.filas_tabla = ui.VStack(height=0, spacing=2)
                        ui.Label(
                            "Intervalos t del 95 % sobre diferencias emparejadas (B - A). Un intervalo que incluye cero no demuestra mejora.",
                            name="tenue",
                            word_wrap=True,
                        )
                        with ui.CollapsableFrame(
                            "Hipótesis, puestos fijos y técnicos efectivos",
                            collapsed=True,
                            height=0,
                        ):
                            self.texto_manifiesto = ui.Label("", name="tenue", word_wrap=True)
                        ui.Spacer(height=10)
                    ui.Spacer(width=14)

        self.vacio_informe = ui.ZStack(height=0)
        with self.vacio_informe:
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=16)
                with ui.VStack(height=0, spacing=6):
                    ui.Spacer(height=16)
                    ui.Label("Sin campaña cargada", name="grupo", height=24)
                    ui.Label(
                        "Pulsa «Ejecutar campaña» para lanzar A contra B, abre «Editor A/B» para ajustar los escenarios o carga un archivo informe.json existente.",
                        name="tenue",
                        word_wrap=True,
                    )
                    ui.Spacer(height=16)
                ui.Spacer(width=16)

    def _construir_editor(self):
        with ui.ZStack(height=0):
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=8):
                    ui.Spacer(height=10)
                    with ui.HStack(height=32, spacing=8):
                        self.btn_a = ui.Button(
                            "Escenario A",
                            name="segmento",
                            width=116,
                            clicked_fn=partial(self._elegir_lado, "A"),
                        )
                        self.btn_b = ui.Button(
                            "Escenario B",
                            name="segmento",
                            width=116,
                            clicked_fn=partial(self._elegir_lado, "B"),
                        )
                        ui.Spacer(width=8)
                        self.btn_form = ui.Button(
                            "Parámetros",
                            name="segmento",
                            width=102,
                            clicked_fn=partial(self._modo, False),
                        )
                        self.btn_json = ui.Button(
                            "JSON",
                            name="segmento",
                            width=74,
                            clicked_fn=partial(self._modo, True),
                        )
                        ui.Spacer(width=8)
                        ui.Label("Plantilla", name="tenue", width=58)
                        self.combo_plantilla = ui.ComboBox(
                            0, *(nombre for nombre, _ in PLANTILLAS_ESCENARIO), width=200
                        ).model
                        self.combo_plantilla.add_item_changed_fn(
                            lambda *_: self._aplicar_plantilla()
                        )
                        ui.Spacer()
                        ui.Button("Importar JSON…", width=124, clicked_fn=self._importar_escenario)
                        self.btn_guardar = ui.Button(
                            "Guardar JSON…", width=124, clicked_fn=self._guardar_escenario
                        )
                    self.aviso_editor = ui.Label("", name="aviso", word_wrap=True, height=0)
                    self.consecuencias_editor = ui.Label(
                        "", name="acento", word_wrap=True, height=0
                    )
                    ui.Spacer(height=8)
                ui.Spacer(width=14)

        self.contenedor_form = ui.VStack(height=0, spacing=12)
        with self.contenedor_form:
            for titulo, nota, claves in GRUPOS_EDITOR:
                with ui.ZStack(height=0):
                    ui.Rectangle(name="tarjeta")
                    with ui.HStack(height=0):
                        ui.Spacer(width=14)
                        with ui.VStack(height=0, spacing=6):
                            ui.Spacer(height=10)
                            with ui.HStack(height=22, spacing=10):
                                ui.Label(titulo, name="grupo", width=0)
                                ui.Label(nota, name="tenue", elided_text=True)
                            ui.Rectangle(height=1, name="raya")
                            ui.Spacer(height=2)
                            for idx in range(0, len(claves), 2):
                                par = claves[idx : idx + 2]
                                with ui.HStack(height=30, spacing=18):
                                    for clave in par:
                                        etiqueta, ejemplo = _CAMPOS_POR_CLAVE[clave]
                                        with ui.HStack(spacing=8):
                                            ui.Label(etiqueta, name="tenue", width=210)
                                            if clave in OPCIONES_ENUM:
                                                opciones = ("Heredar", *OPCIONES_ENUM[clave])
                                                modelo = ui.ComboBox(0, *opciones).model
                                                modelo.add_item_changed_fn(
                                                    lambda *_: self._validar_desde_ui()
                                                )
                                                self.entradas[clave] = ("enum", modelo, opciones)
                                            else:
                                                with ui.ZStack():
                                                    campo = ui.StringField(
                                                        tooltip=f"Ejemplo: {ejemplo} · Vacío = heredar"
                                                    )
                                                    pista = ui.Label(
                                                        f"  Ej: {ejemplo}", name="tenue"
                                                    )
                                                self._vincular_foco(campo.model)
                                                campo.model.add_value_changed_fn(
                                                    lambda *_: self._validar_desde_ui()
                                                )
                                                self.entradas[clave] = (
                                                    "texto",
                                                    campo.model,
                                                    pista,
                                                )
                                    if len(par) == 1:
                                        ui.Spacer()
                            ui.Spacer(height=10)
                        ui.Spacer(width=14)

        self.contenedor_json = ui.ZStack(height=0, visible=False)
        with self.contenedor_json:
            ui.Rectangle(name="tarjeta")
            with ui.HStack(height=0):
                ui.Spacer(width=14)
                with ui.VStack(height=0, spacing=6):
                    ui.Spacer(height=10)
                    ui.Label("Diferencias sobre A996_base en formato JSON", name="grupo", height=22)
                    campo_json = ui.StringField(multiline=True, height=240)
                    self.modelo_json = campo_json.model
                    self._vincular_foco(self.modelo_json)
                    self.modelo_json.add_value_changed_fn(lambda *_: self._validar_desde_ui())
                    ui.Spacer(height=10)
                ui.Spacer(width=14)

        self._cargar_en_editor()

    def _vincular_foco(self, modelo):
        modelo.add_begin_edit_fn(lambda _: setattr(self.i, "escribiendo", True))
        modelo.add_end_edit_fn(lambda _: setattr(self.i, "escribiendo", False))

    def _etiqueta_escenario(self, lado: str) -> str:
        n = len(self.escenarios[lado])
        return f"{lado}: A996_base" if not n else f"{lado}: {n} cambio" + ("s" if n > 1 else "")

    def _resumen_ab(self):
        return f"{self._etiqueta_escenario('A')}  ·  {self._etiqueta_escenario('B')}"

    def ver_seccion(self, seccion: str):
        self.seccion = seccion
        self.panel_analisis.visible = seccion == "analisis"
        self.panel_editor.visible = seccion == "editor"
        self.i.cabecera.marcar()
        if seccion == "analisis" and self.informe:
            self._pintar()

    def mostrar(self, visible: bool):
        self.marco.visible = visible
        if visible and not self.cargado_inicial:
            self.cargado_inicial = True
            self._cargar_ultimo_informe()
        if visible and self.seccion == "analisis" and self.informe:
            self._pintar()

    def refrescar_tema(self):
        if self.informe:
            self._pintar()

    def _cargar_ultimo_informe(self):
        carpeta = RAIZ / "build/plantasim/campanas"
        if not carpeta.exists():
            return
        informes = sorted(
            carpeta.glob("*/informe.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for ruta in informes:
            try:
                self._mostrar_informe(json.loads(ruta.read_text(encoding="utf-8")))
                return
            except (OSError, TypeError, ValueError, json.JSONDecodeError) as _:
                continue

    def _elegir_lado(self, lado: str):
        if not self._validar_desde_ui():
            return
        self.lado = lado
        self._cargar_en_editor()

    def _modo(self, en_json: bool):
        if not self._validar_desde_ui():
            return
        self.modo_json = en_json
        self.contenedor_form.visible = not en_json
        self.contenedor_json.visible = en_json
        self._cargar_en_editor()

    def _aplicar_plantilla(self):
        if self.sincronizando:
            return
        idx = self.combo_plantilla.get_item_value_model().as_int
        _, plantilla = PLANTILLAS_ESCENARIO[idx]
        self.escenarios[self.lado] = json.loads(json.dumps(plantilla))
        self._cargar_en_editor()

    def _cargar_en_editor(self):
        self.sincronizando = True
        try:
            actual = self.escenarios[self.lado]
            self.btn_a.checked = self.lado == "A"
            self.btn_b.checked = self.lado == "B"
            self.btn_form.checked = not self.modo_json
            self.btn_json.checked = self.modo_json
            for clave, (tipo, modelo, extra) in self.entradas.items():
                if tipo == "enum":
                    val = actual.get(clave, "")
                    modelo.get_item_value_model().as_int = extra.index(val) if val in extra else 0
                elif clave not in actual:
                    modelo.as_string = ""
                    extra.visible = True
                else:
                    v = actual[clave]
                    modelo.as_string = (
                        v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
                    )
                    extra.visible = False
            self.modelo_json.as_string = json.dumps(actual, ensure_ascii=False, indent=2)
        finally:
            self.sincronizando = False
        self._validar_desde_ui()

    def _validar_desde_ui(self) -> bool:
        if self.sincronizando:
            return True
        try:
            if self.modo_json:
                crudo = json.loads(self.modelo_json.as_string.strip() or "{}")
            else:
                crudo = {}
                for clave, (tipo, modelo, extra) in self.entradas.items():
                    if tipo == "enum":
                        idx = modelo.get_item_value_model().as_int
                        if idx > 0:
                            crudo[clave] = extra[idx]
                    else:
                        txt = modelo.as_string.strip()
                        extra.visible = not txt
                        if txt:
                            crudo[clave] = json.loads(txt)
            limpio, avisos = validar_escenario(crudo)
            self.escenarios[self.lado] = limpio
            if not self.modo_json:
                self.sincronizando = True
                try:
                    self.modelo_json.as_string = json.dumps(limpio, ensure_ascii=False, indent=2)
                finally:
                    self.sincronizando = False
            self.aviso_editor.text = ""
            self.consecuencias_editor.text = " ".join(avisos)
            self.btn_guardar.enabled = True
            if not self.tarea:
                self.estado_campana.text = self._resumen_ab()
            return True
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            self.aviso_editor.text = str(exc)
            self.btn_guardar.enabled = False
            return False

    def _importar_escenario(self):
        ruta = elegir(False, "", "*.json")
        if not ruta:
            return
        try:
            crudo = json.loads(Path(ruta).read_text(encoding="utf-8-sig"))
            limpio, _ = validar_escenario(crudo)
            self.escenarios[self.lado] = limpio
            self._cargar_en_editor()
        except (OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
            self.aviso_editor.text = str(exc)

    def _guardar_escenario(self):
        if not self._validar_desde_ui():
            return
        ruta = elegir(True, f"escenario-{self.lado.lower()}.json", "*.json")
        if ruta:
            Path(ruta).write_text(
                json.dumps(self.escenarios[self.lado], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    def lanzar_o_cancelar(self):
        if self.tarea:
            self.tarea.cancel()
            return
        if not self._validar_desde_ui():
            self.ver_seccion("editor")
            return
        self.i.lanzar(self._ejecutar())

    async def _ejecutar(self):
        n = self.n_replicas.as_int
        if n < 2:
            self.estado_campana.text = "Se necesitan al menos 2 pares de réplicas."
            return
        self.s.reproducir(False)
        self.boton_ejecutar.text = "Cancelar"
        self.estado_campana.text = "Preparando la campaña…"
        with tempfile.TemporaryDirectory(prefix="plantasim-ab-") as carpeta:
            ruta_a = Path(carpeta) / "A.json"
            ruta_b = Path(carpeta) / "B.json"
            ruta_a.write_text(
                json.dumps(self.escenarios["A"], ensure_ascii=False), encoding="utf-8"
            )
            ruta_b.write_text(
                json.dumps(self.escenarios["B"], ensure_ascii=False), encoding="utf-8"
            )
            self.tarea = asyncio.create_task(
                self.s.campana(
                    str(ruta_a),
                    str(ruta_b),
                    n,
                    partial(setattr, self.estado_campana, "text"),
                )
            )
            try:
                resultado = await self.tarea
                datos = json.loads(Path(resultado).read_text(encoding="utf-8"))
                self._mostrar_informe(datos)
                self.ver_seccion("analisis")
                self.estado_campana.text = f"Completada · {n} pares · {Path(resultado).parent.name}"
            except asyncio.CancelledError:
                if not self.tarea.done():
                    self.tarea.cancel()
                    try:
                        await self.tarea
                    except asyncio.CancelledError:
                        pass
                self.estado_campana.text = "Campaña cancelada. Los pares completos se conservan."
            except (TypeError, ValueError, OSError, json.JSONDecodeError) as exc:
                self.estado_campana.text = str(exc)
            finally:
                self.tarea = None
                self.boton_ejecutar.text = "Ejecutar campaña"

    def abrir_informe(self):
        ruta = elegir(False, "", "*.json")
        if not ruta:
            return
        try:
            datos = json.loads(Path(ruta).read_text(encoding="utf-8-sig"))
            self._mostrar_informe(datos)
            self.ver_seccion("analisis")
            self.estado_campana.text = f"Informe abierto: {Path(ruta).name}"
        except (OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
            self.i.avisar(str(exc))

    def _seleccionar_kpi(self, idx: int):
        self.combo_indicador.get_item_value_model().as_int = idx
        if self.vista_idx == 3:
            self._elegir_vista(1)
        else:
            self._pintar()

    def _elegir_vista(self, idx: int):
        self.vista_idx = idx
        for i, btn in enumerate(self.botones_vista):
            btn.checked = i == idx
        self._pintar()

    def _mostrar_informe(self, datos: dict):
        self.informe = validar_informe(datos)
        m = self.informe["manifiesto"]
        pares = self.informe["pares"]
        difs = self.informe["diferencias"]
        self.titulo_informe.text = f"Segundo turno · {len(pares)} pares"
        self.contexto_informe.text = f"{m['base']} · {pares[0]['campana']} · Semilla {m['semilla']}"
        self.texto_manifiesto.text = json.dumps(m, ensure_ascii=False, indent=2)

        self.tarjetas_kpi.clear()
        with self.tarjetas_kpi:
            for idx, k in enumerate(CLAVES_KPI):
                med_a = sum(p["A"][k] for p in pares) / len(pares)
                med_b = sum(p["B"][k] for p in pares) / len(pares)
                d = difs[k]
                con_efecto = d["ic95_inf"] > 0 or d["ic95_sup"] < 0
                with ui.ZStack(height=0):
                    ui.Rectangle(
                        name="tarjeta_activa" if con_efecto else "tarjeta",
                        mouse_pressed_fn=lambda *_, idx=idx: self._seleccionar_kpi(idx),
                        tooltip="Pulsa para mostrar este indicador en la gráfica",
                    )
                    with ui.HStack(height=0):
                        ui.Spacer(width=12)
                        with ui.VStack(height=0, spacing=2):
                            ui.Spacer(height=8)
                            ui.Label(TITULOS[k], name="tenue", elided_text=True)
                            ui.Label(f"Δ {_fmt_delta(d['media'])}", name="cifra_sm")
                            ui.Label(f"A {_fmt(med_a)} · B {_fmt(med_b)}", name="tenue")
                            ui.Label(
                                f"IC95 [{_fmt(d['ic95_inf'])}, {_fmt(d['ic95_sup'])}]",
                                name="acento" if con_efecto else "tenue",
                                elided_text=True,
                            )
                            ui.Spacer(height=8)
                        ui.Spacer(width=12)

        self.filas_tabla.clear()
        with self.filas_tabla:
            for idx, k in enumerate(CLAVES_KPI):
                med_a = sum(p["A"][k] for p in pares) / len(pares)
                med_b = sum(p["B"][k] for p in pares) / len(pares)
                d = difs[k]
                celdas = (
                    TITULOS[k],
                    _fmt(med_a),
                    _fmt(med_b),
                    _fmt_delta(d["media"]),
                    f"{_fmt(d['ic95_inf'])} a {_fmt(d['ic95_sup'])}",
                )
                with ui.ZStack(height=26):
                    ui.Rectangle(
                        name="fila",
                        mouse_pressed_fn=lambda *_, idx=idx: self._seleccionar_kpi(idx),
                    )
                    with ui.HStack():
                        for texto, (_, ancho) in zip(celdas, COLUMNAS_TABLA, strict=True):
                            ui.Label(
                                texto,
                                width=ancho,
                                alignment=ui.Alignment.LEFT_CENTER
                                if ancho == COLUMNAS_TABLA[0][1]
                                else ui.Alignment.RIGHT_CENTER,
                            )
        self.vacio_informe.visible = False
        self.bloque_informe.visible = True
        self._pintar()

    def _seleccion_grafica(self) -> tuple[str, str]:
        idx_k = self.combo_indicador.get_item_value_model().as_int
        return INDICADORES[idx_k][0], VISTAS_CAMPANA[self.vista_idx][0]

    def _pintar(self):
        if not self.informe:
            return
        k, vista = self._seleccion_grafica()
        self.combo_indicador_w.enabled = vista != "familias"
        self.imagen = dibujar_campana(
            self.informe,
            k,
            vista,
            ancho=ANCHO_GRAFICA,
            alto=ALTO_GRAFICA,
            oscuro=self.i.oscuro,
        )
        rgba = como_rgba(self.imagen)
        self.proveedor.set_data_array(rgba, [ANCHO_GRAFICA, ALTO_GRAFICA])

    def guardar_csv(self):
        if not self.informe:
            self.i.avisar("No hay ningún informe de campaña cargado.")
            return
        ruta = elegir(True, "pares.csv", "*.csv")
        if ruta:
            Path(ruta).write_text(csv_pares(self.informe), encoding="utf-8-sig")

    def guardar_png(self):
        if not self.imagen:
            self.i.avisar("No hay ninguna gráfica cargada.")
            return
        k, vista = self._seleccion_grafica()
        nombre = "salidas-familia.png" if vista == "familias" else f"{k}-{vista}.png"
        ruta = elegir(True, nombre, "*.png")
        if ruta:
            self.imagen.save(ruta, format="PNG")
