"""Barra de título de la aplicación, con una pestaña por tarea, y la cinta con las órdenes de la pestaña abierta."""

from functools import partial
from pathlib import Path

from omni import ui

from .buscador import Buscador
from .gemelo import RECURSOS
from .marco import Marco

ICONOS = Path(__file__).resolve().parents[2] / "data/iconos"
TITULO_PX, CINTA_PX = 36, 78
BOTON_PX, ICONO_PX, FILA_PX = 68, 24, 32
DE_MARCA = {"": "ninguna", "cambios": "cambios", "estado": "calidad"}
EDIFICIO = ("entrada", "aparcamiento", "porteria")


def icono(nombre):
    return str(ICONOS / f"{nombre}.svg")


class Cabecera:
    def __init__(self, interfaz):
        self.i, self.s = interfaz, interfaz.s
        self.abierta, self.plegada = "Planta", False
        self.botones = {}
        self.menu = None
        self.pestanas = {
            "Planta": self._planta,
            "Logística": self._logistica,
            "Recinto": self._recinto,
            "Simulación": self._simulacion,
            "Análisis": self._analisis,
            "Experimentos": self._experimentos,
            "Presentación": self._presentacion,
        }
        self.ventana = None
        self.buscador = Buscador(interfaz, self._todas, icono)

    @property
    def alto(self):
        return TITULO_PX + (0 if self.plegada else CINTA_PX)

    def integrar(self):
        """Quita el marco de Windows cuando la cabecera ya puede sustituirlo."""
        self.ventana = Marco(self._arrastra)

    def _arrastra(self, punto):
        return self.i.dentro(self.barra, punto) and not any(
            self.i.dentro(w, punto) for w in (self.archivo, self.marco_pestanas, self.mandos)
        )

    # Barra de título
    def construir(self):
        with ui.VStack():
            self.barra = ui.ZStack(height=TITULO_PX)
            with self.barra:
                ui.Rectangle(name="titulo")
                with ui.HStack():
                    ui.Spacer(width=12)
                    with ui.VStack(width=18):
                        ui.Spacer()
                        ui.Image(icono("app"), width=18, height=18, name="acento")
                        ui.Spacer()
                    ui.Spacer(width=8)
                    ui.Label("PlantaSim", name="marca", width=0)
                    ui.Spacer(width=12)
                    self.archivo = ui.Button(
                        "Archivo", name="archivo", width=0, clicked_fn=self._abrir_archivo
                    )
                    ui.Spacer(width=6)
                    self.marco_pestanas = ui.HStack(width=0)
                    with self.marco_pestanas:
                        self.rotulos = {n: self._pestana(n) for n in self.pestanas}
                    ui.Spacer()
                    self.titulo = ui.Label("", name="documento", width=0)
                    ui.Spacer()
                    self.mandos = ui.HStack(width=0)
                    with self.mandos:
                        self.lupa = self._de_ventana("buscar", self.buscador.abrir)
                        self.lupa.tooltip = "Buscar una orden (S)"
                        ui.Spacer(width=8)
                        self._de_ventana("minimizar", lambda: self.ventana.minimizar())
                        self.ampliar = self._de_ventana(
                            "maximizar", lambda: self.ventana.alternar()
                        )
                        self._de_ventana("cerrar", lambda: self.ventana.cerrar(), "salir")
            self.cinta = ui.ZStack(height=CINTA_PX)
            with self.cinta:
                ui.Rectangle(name="cinta")
                with ui.VStack():
                    with ui.HStack():
                        ui.Spacer(width=6)
                        self.grupos = ui.HStack(width=0)
                        ui.Spacer()
                        self.produccion = ui.HStack(width=0)
                        ui.Spacer(width=14)
                    ui.Rectangle(height=1, name="raya")

    def _pestana(self, nombre):
        with ui.ZStack(width=0):
            boton = ui.Button(
                nombre, name="pestana", width=0, clicked_fn=partial(self.elegir, nombre)
            )
            with ui.VStack():
                ui.Spacer()
                raya = ui.Rectangle(height=2, name="acento", visible=False)
        return boton, raya

    def _de_ventana(self, dibujo, orden, estilo="mando"):
        return ui.Button(
            name=estilo,
            image_url=icono(dibujo),
            image_width=16,
            image_height=16,
            width=44,
            clicked_fn=orden,
        )

    def elegir(self, nombre):
        """Abre una pestaña. Si ya estaba abierta, pliega o despliega la cinta."""
        self.plegada = not self.plegada if nombre == self.abierta else False
        self.abierta = nombre
        self.cinta.visible = not self.plegada
        self.rellenar()
        self.i.recolocar()

    def seguir(self, modo):
        """Muestra la pestaña de la vista nueva, sin desplegar la cinta."""
        t = self.s.turno
        suya = (
            "Recinto"
            if modo in t["pisos"] or modo in EDIFICIO or modo in t["servicios"]
            else "Logística"
            if modo in t["recinto"] or self.s.muelle
            else "Planta"
        )
        self._mostrar(suya)

    def _mostrar(self, nombre):
        if nombre != self.abierta:
            self.abierta = nombre
            self.rellenar()

    # Cinta
    def rellenar(self):
        self.i.resultados.mostrar(self.abierta == "Análisis")
        self.i.campanas.mostrar(self.abierta == "Experimentos")
        for nombre, (boton, raya) in self.rotulos.items():
            boton.selected = raya.visible = nombre == self.abierta
        self.botones = {}
        self.grupos.clear()
        with self.grupos:
            for titulo, ordenes in self.pestanas[self.abierta]():
                with ui.VStack(width=0):
                    ui.Spacer(height=4)
                    with ui.HStack(height=52, spacing=2):
                        for clave, texto, dibujo, orden, ayuda in ordenes:
                            ancho = max(BOTON_PX, 7 * len(texto) + 14)
                            self.botones[clave] = ui.Button(
                                texto,
                                name="orden",
                                image_url=icono(dibujo),
                                image_width=ancho - 8,
                                image_height=ICONO_PX,
                                width=ancho,
                                spacing=3,
                                tooltip=ayuda,
                                clicked_fn=orden,
                            )
                    ui.Label(titulo, name="pie", height=16, alignment=ui.Alignment.CENTER)
                with ui.VStack(width=13):
                    ui.Spacer(height=10)
                    with ui.HStack():
                        ui.Spacer(width=6)
                        ui.Rectangle(width=1, name="raya")
                    ui.Spacer(height=10)
        self.marcar()

    def marcar(self):
        """Pone al día qué órdenes están activas y cuáles se pueden usar."""
        s, i = self.s, self.i
        mapa = i.selector_mapa.get_item_value_model().as_int if hasattr(i, "selector_mapa") else 0
        activas = {
            s.modo,
            "marca/" + s.marcas,
            "oscuro" if i.oscuro else "claro",
            "orden/carga" if i.resultados.por_carga else "orden/ruta",
            "analisis/" + i.resultados.seccion,
            "exp/" + i.campanas.seccion,
            *(["mapa/" + str(mapa)] if 1 <= mapa <= 3 else []),
            *(["mapa/dif"] if mapa > 3 else []),
            *(["exterior"] if s.modo in EDIFICIO else []),
            *(["oficinas"] if s.modo in s.turno["pisos"] else []),
            *(k for k, v in (("nave", s.abierta and s.aerea), ("estados", s.estados)) if v),
            *(k for k, v in (("interior", s.interior), ("inventario", i.ver_inventario)) if v),
        }
        for clave, boton in self.botones.items():
            boton.enabled = self._usable(clave)
            boton.selected = clave in activas and boton.enabled

    def _usable(self, clave):
        s = self.s
        pisos = list(s.turno["pisos"])
        escalera = s.modo in pisos and not s.paseo
        condiciones = {
            "nave": s.aerea,
            "interior": s.modo == "foco" and s.turno["puestos"][s.seleccion]["carcasa"],
            "subir": escalera and s.modo != pisos[-1],
            "bajar": escalera and s.modo != pisos[0],
            "inventario": s.modo in s.turno["recinto"],
        }
        return bool(condiciones.get(clave, True))

    def _todas(self):
        """Órdenes de todas las pestañas y del menú Archivo, para el buscador."""
        todas = []

        def anadir(lugar, texto, dibujo, usar, ayuda="", usable=True):
            todas.append(
                {
                    "texto": texto,
                    "dibujo": dibujo,
                    "usar": usar,
                    "ayuda": ayuda,
                    "usable": usable,
                    "lugar": lugar,
                    "busca": (texto, lugar, ayuda),
                }
            )

        def en_su_pestana(pestana, orden):
            self._mostrar(pestana)
            orden()

        for pestana, grupos in self.pestanas.items():
            for titulo, ordenes in grupos():
                for clave, texto, dibujo, orden, ayuda in ordenes:
                    if clave in ("retroceso", "exterior", "oficinas"):
                        continue
                    anadir(
                        f"{pestana}  ·  {titulo}",
                        texto,
                        dibujo,
                        partial(en_su_pestana, pestana, orden),
                        ayuda,
                        self._usable(clave),
                    )
        for texto, dibujo, orden in self._maniobras():
            anadir("Logística  ·  Patio", "Retroceso " + texto, dibujo, orden)
        for texto, dibujo, orden in self._exterior():
            anadir("Recinto  ·  Exterior", texto, dibujo, orden)
        for texto, dibujo, orden in self._oficinas():
            anadir("Recinto  ·  Oficinas", texto, dibujo, orden)
        anadir("Pestaña", "Análisis", "orden_carga", partial(self.elegir, "Análisis"))
        anadir("Pestaña", "Experimentos", "simular", partial(self.elegir, "Experimentos"))
        anadir("Panel", "Lista de puestos", "izquierda", partial(self.i.panel, "Puestos"))
        anadir("Panel", "Ficha del puesto", "derecha", partial(self.i.panel, "Puesto"))
        for grupo in self._de_archivo()[1:]:
            for texto, dibujo, orden in grupo:
                anadir("Archivo", texto, dibujo, orden)
        return todas

    def _vistas(self, *claves):
        nombres = {**self.s.turno["vistas"], **self.s.turno["pisos"]}
        return [
            (k, nombres[k], k, partial(self.i.ir_a_vista, k), "") for k in claves if k in nombres
        ]

    def _planta(self):
        return [
            (
                "Vista general",
                [
                    *self._vistas("planta", "plano"),
                    (
                        "nave",
                        "Abrir nave",
                        "nave",
                        self.s.alternar_cubierta,
                        "Retirar o reponer la cubierta y las fachadas",
                    ),
                ],
            ),
            (
                "Puesto elegido",
                [
                    *self._vistas("foco", "pieza"),
                    (
                        "interior",
                        "Ver interior",
                        "interior",
                        self.i.interior,
                        "Retirar o reponer la carcasa de esta máquina",
                    ),
                ],
            ),
            (
                "Mapas 3D",
                [
                    (
                        "mapa/1",
                        "Utilización",
                        "orden_carga",
                        partial(self.i.elegir_mapa, 1),
                        "Porcentaje de trabajo en la ventana sobre cada máquina",
                    ),
                    (
                        "mapa/2",
                        "Bloqueo",
                        "cambios",
                        partial(self.i.elegir_mapa, 2),
                        "Minutos bloqueados por salida o cola sobre cada máquina",
                    ),
                    (
                        "mapa/3",
                        "Espera",
                        "calidad",
                        partial(self.i.elegir_mapa, 3),
                        "Minutos de espera de personal sobre cada máquina",
                    ),
                    (
                        "mapa/dif",
                        "Mapa B - A",
                        "estados",
                        partial(self.i.elegir_mapa, 4),
                        "Comparar en 3D esta ejecución (B) frente a un paquete A",
                    ),
                ],
            ),
        ]

    def _logistica(self):
        s = self.s
        if not s.turno["jornada"]:
            return [
                (
                    "El segundo turno no lleva almacenes ni camiones",
                    [
                        (
                            "abrir",
                            "Abrir jornada completa",
                            "jornada",
                            self._orden(partial(s.abrir, RECURSOS / "jornada.jsonl.gz")),
                            "",
                        )
                    ],
                )
            ]
        marcas = [
            ("marca/" + k, texto, DE_MARCA[k], partial(self.i.marcar_huecos, k), m["texto"])
            for (k, m), texto in zip(
                s.turno["marcas"].items(), ("Sin marcas", "Cambios", "Calidad"), strict=True
            )
        ]
        patio = self._vistas("patio")
        if s.turno["retrocesos"]:
            patio.append(
                (
                    "retroceso",
                    "Retroceso",
                    "retroceso",
                    self._retrocesos,
                    "Ver la marcha atrás de un camión hasta su muelle",
                )
            )
        return [
            ("Almacenes", self._vistas("recepcion", "expedicion", "pasillo")),
            ("Patio", patio),
            (
                "Existencias",
                [
                    (
                        "inventario",
                        "Inventario",
                        "inventario",
                        self.i.inventario,
                        "Bastidores, huecos libres y camiones",
                    )
                ],
            ),
            ("Marcas en los huecos", marcas),
        ]

    def _recinto(self):
        edificio = []
        if self._exterior():
            edificio.append(
                (
                    "exterior",
                    "Exterior",
                    "entrada",
                    self._abrir_exterior,
                    "Entrada, aparcamiento y portería",
                )
            )
        if self._oficinas():
            edificio.append(
                (
                    "oficinas",
                    "Oficinas",
                    "oficina2",
                    self._abrir_oficinas,
                    "Plantas del edificio de oficinas",
                )
            )
        edificio += [
            ("subir", "Subir", "subir", partial(self.s.escaleras, 1), "Subir por la escalera"),
            ("bajar", "Bajar", "bajar", partial(self.s.escaleras, -1), "Bajar por la escalera"),
        ]
        return [
            ("Laboratorio", self._vistas("metrologia", "limpieza")),
            ("Taller y fluidos", self._vistas("fluidos", "residuos", "utillaje", "taller")),
            ("Edificio", edificio),
        ]

    def _simulacion(self):
        s = self.s
        grupos = [
            (
                "Ejecutar",
                [
                    (
                        "simular",
                        "Nueva simulación",
                        "simular",
                        self.i.dialogo,
                        "Referencia reproducible, avería explícita o A996_base",
                    ),
                    (
                        "comparar",
                        "Comparar B - A",
                        "estados",
                        self._orden(self.i.comparar),
                        "Elegir A y mantener la ejecución abierta como B en el mapa 3D",
                    ),
                ],
            ),
            (
                "Abrir",
                [
                    (
                        "jornada",
                        "Jornada completa",
                        "jornada",
                        self._orden(partial(s.abrir, RECURSOS / "jornada.jsonl.gz")),
                        "24 h con almacenes, muelles y camiones",
                    ),
                    (
                        "turno",
                        "Segundo turno",
                        "turno",
                        self._orden(partial(s.abrir, RECURSOS / "turno.jsonl.gz")),
                        "Turno de 8 h",
                    ),
                    ("archivo", "Archivo", "abrir", self._orden(self.i.abrir), "Turno guardado"),
                ],
            ),
        ]
        if s.turno["jornada"]:
            grupos.append(
                (
                    "Comprobar",
                    [
                        (
                            "contactos",
                            "Revisar contactos",
                            "contactos",
                            self._orden(self.i.contactos),
                            "Buscar qué se toca en los dos minutos siguientes",
                        )
                    ],
                )
            )
        return grupos

    def _analisis(self):
        r = self.i.resultados
        return [
            (
                "Sección",
                [
                    (
                        "analisis/resumen",
                        "Resumen",
                        "inventario",
                        partial(r.ver_seccion, "resumen"),
                        "Familias, ley de Little, energía, Gantt interactivo y gráfica",
                    ),
                    (
                        "analisis/graficas",
                        "Gráficas",
                        "imagen",
                        partial(r.ver_seccion, "graficas"),
                        "Desglose del tiempo de paso, capacidad por familia y cola horaria",
                    ),
                    (
                        "analisis/puestos",
                        "Puestos",
                        "orden_carga",
                        partial(r.ver_seccion, "puestos"),
                        "Balance de pérdidas por línea, grupo y puesto con salto al 3D",
                    ),
                ],
            ),
            (
                "Orden de puestos",
                [
                    (
                        "orden/ruta",
                        "Ruta",
                        "orden_ruta",
                        partial(r.ordenar, False),
                        "En el orden en que pasa la pieza",
                    ),
                    (
                        "orden/carga",
                        "Más ocupados",
                        "orden_carga",
                        partial(r.ordenar, True),
                        "Primero los que más tiempo trabajan",
                    ),
                ],
            ),
            (
                "Exportar",
                [
                    (
                        "tabla",
                        "Tabla CSV",
                        "guardar",
                        self._orden(r.guardar),
                        "Reparto del tiempo de cada puesto",
                    ),
                    (
                        "grafica_turno",
                        "Gráfica PNG",
                        "imagen",
                        r.guardar_grafica,
                        "Guardar la gráfica activa del turno",
                    ),
                ],
            ),
        ]

    def _experimentos(self):
        c = self.i.campanas
        return [
            (
                "Sección",
                [
                    (
                        "exp/analisis",
                        "Comparador A/B",
                        "orden_carga",
                        partial(c.ver_seccion, "analisis"),
                        "Tabla estadística, tarjetas de cambio y las cinco gráficas A/B",
                    ),
                    (
                        "exp/editor",
                        "Editor A/B",
                        "simular",
                        partial(c.ver_seccion, "editor"),
                        "Configurar escenarios A y B por bloques o en JSON",
                    ),
                ],
            ),
            (
                "Campaña",
                [
                    (
                        "lanzar_campana",
                        "Ejecutar A/B",
                        "simular",
                        c.lanzar_o_cancelar,
                        "Lanzar o cancelar la campaña emparejada actual",
                    ),
                    (
                        "abrir_informe",
                        "Abrir informe",
                        "abrir",
                        c.abrir_informe,
                        "Cargar un archivo informe.json de campaña A/B",
                    ),
                ],
            ),
            (
                "Exportar",
                [
                    (
                        "campana_csv",
                        "Pares CSV",
                        "guardar",
                        c.guardar_csv,
                        "Guardar la tabla de réplicas emparejadas en CSV",
                    ),
                    (
                        "campana_png",
                        "Gráfica PNG",
                        "imagen",
                        c.guardar_png,
                        "Guardar la gráfica A/B activa en PNG",
                    ),
                ],
            ),
        ]

    def _presentacion(self):
        i = self.i
        return [
            (
                "Guardar",
                [
                    ("imagen", "Imagen", "imagen", self._orden(i.imagen), "Imagen PNG de la vista"),
                    (
                        "presentacion",
                        "Alta calidad",
                        "presentacion",
                        self._orden(i.presentacion),
                        "Imagen de presentación, con trazado de caminos",
                    ),
                    ("video", "Vídeo", "video", self._orden(i.video), "Grabar la reproducción"),
                ],
            ),
            (
                "Aspecto",
                [
                    (
                        "estados",
                        "Colores de estado",
                        "estados",
                        lambda: i.colorear(not self.s.estados),
                        "Mostrar u ocultar la peana y la baliza de cada máquina",
                    ),
                    ("claro", "Claro", "claro", partial(i.tema, False), "Tema claro"),
                    ("oscuro", "Oscuro", "oscuro", partial(i.tema, True), "Tema oscuro"),
                ],
            ),
        ]

    def _orden(self, tarea):
        return lambda: self.i.lanzar(tarea())

    # Menús
    def _desplegar(self, bajo, opciones):
        alto = sum(FILA_PX if o else 9 for o in opciones) + 12
        menu = self.menu = ui.Window(
            "Opciones",
            width=280,
            height=alto,
            padding_x=0,
            padding_y=0,
            position_x=bajo.screen_position_x,
            position_y=bajo.screen_position_y + bajo.computed_height,
            flags=ui.WINDOW_FLAGS_POPUP
            | ui.WINDOW_FLAGS_NO_TITLE_BAR
            | ui.WINDOW_FLAGS_NO_RESIZE
            | ui.WINDOW_FLAGS_NO_MOVE
            | ui.WINDOW_FLAGS_NO_SCROLLBAR,
        )

        def usar(orden):
            menu.visible = False
            orden()

        menu.frame.set_style(self.i.estilo)
        with menu.frame, ui.ZStack():
            ui.Rectangle(name="menu")
            with ui.VStack():
                ui.Spacer(height=6)
                for o in opciones:
                    if not o:
                        with ui.VStack(height=9):
                            ui.Spacer()
                            ui.Rectangle(height=1, name="raya")
                            ui.Spacer()
                        continue
                    texto, dibujo, orden = o
                    with ui.ZStack(height=FILA_PX):
                        ui.Rectangle(
                            name="fila", mouse_released_fn=lambda *_, orden=orden: usar(orden)
                        )
                        with ui.HStack(spacing=12):
                            ui.Spacer(width=2)
                            with ui.VStack(width=18):
                                ui.Spacer()
                                ui.Image(icono(dibujo), width=18, height=18, name="menu")
                                ui.Spacer()
                            ui.Label(texto)
                ui.Spacer(height=6)

    @property
    def desplegado(self):
        return bool(self.menu and self.menu.visible) or self.buscador.abierto

    def _abrir_archivo(self):
        primero, *otros = self._de_archivo()
        self._desplegar(self.archivo, sum(([None, *grupo] for grupo in otros), primero))

    def _de_archivo(self):
        i, abrir = self.i, self.s.abrir
        jornada, turno = (partial(abrir, RECURSOS / f"{n}.jsonl.gz") for n in ("jornada", "turno"))
        return [
            [
                ("Abrir jornada completa", "jornada", self._orden(jornada)),
                ("Abrir segundo turno", "turno", self._orden(turno)),
                ("Abrir archivo…", "abrir", self._orden(i.abrir)),
            ],
            [
                ("Guardar turno…", "guardar", self._orden(i.guardar_turno)),
                ("Guardar balance en CSV…", "inventario", self._orden(i.balance)),
                ("Guardar escena USD…", "pieza", self._orden(i.guardar_escena)),
            ],
            [
                ("Copiar código de ejecución", "contactos", self._orden(i.copiar)),
            ],
            [
                ("Salir", "cerrar", self.ventana.cerrar),
            ],
        ]

    def _retrocesos(self):
        self._desplegar(self.botones["retroceso"], self._maniobras())

    def _maniobras(self):
        return [
            (
                f"{m['nombre']}, {self.i.hora(m['t'])}",
                "retroceso",
                partial(self.i.retroceso, m),
            )
            for m in self.s.turno["retrocesos"]
        ]

    def _exterior(self):
        nombres = self.s.turno["vistas"]
        return [(nombres[k], k, partial(self.i.ir_a_vista, k)) for k in EDIFICIO if k in nombres]

    def _abrir_exterior(self):
        self._desplegar(self.botones["exterior"], self._exterior())

    def _oficinas(self):
        return [
            (nombre, k, partial(self.i.ir_a_vista, k))
            for k, nombre in self.s.turno["pisos"].items()
        ]

    def _abrir_oficinas(self):
        self._desplegar(self.botones["oficinas"], self._oficinas())

    # Datos
    def turno(self):
        self.titulo.text = "Planta de Tarancón  ·  " + self.s.turno["titulo"]
        self.produccion.clear()
        self.n_familia = {}
        with self.produccion:
            for k, texto in self.s.turno["familias"].items():
                with ui.VStack(width=104):
                    ui.Spacer(height=8)
                    ui.Label(texto, name="tenue", height=16)
                    with ui.HStack(height=24, spacing=5):
                        acabadas = ui.Label("", name="cifra", width=0)
                        ui.Label("acabadas", name="tenue")
                    en_curso = ui.Label("", name="tenue", height=16)
                    ui.Spacer()
                self.n_familia[k] = en_curso, acabadas
        self.rellenar()

    def cuadro(self, produccion):
        for k, en_curso, acabadas in produccion:
            self.n_familia[k][0].text = f"{en_curso} en curso"
            self.n_familia[k][1].text = str(acabadas)

    def al_medir(self):
        dibujo = "restaurar" if self.ventana and self.ventana.maximizada else "maximizar"
        self.ampliar.image_url = icono(dibujo)

    def habilitar(self, activo):
        for w in (self.archivo, self.marco_pestanas, self.lupa, self.cinta):
            w.enabled = activo

    def cerrar(self):
        if self.ventana:
            self.ventana.soltar()
        if self.menu:
            self.menu.destroy()
        self.buscador.cerrar()
