"""Vistas por nivel del programa de oficinas y servicios al personal."""

from html import escape

ESTILOS_PLANOS_SOCIALES = """
.planos-sociales { margin: 2rem 0; }
.plano-social { margin: 1.5rem 0 2rem; }
.plano-social h3 { margin: 0 0 .25rem; }
.plano-social p { margin: .25rem 0 .75rem; }
.plano-social-scroll { overflow-x: auto; }
.plano-social-dibujo { width: 100%; max-width: 800px; min-width: 620px; }
.plano-social-cuerpo { display: grid; aspect-ratio: 36 / 20; }
.plano-social-columna { display: grid; min-height: 0; grid-template-columns: minmax(0, 1fr); }
.plano-social-espacio {
  box-sizing: border-box; min-height: 0; min-width: 0; display: flex;
  flex-direction: column; justify-content: center; align-items: center; text-align: center;
  padding: 3px 6px; border: 1px solid #9a8064; background: #faecd8; color: #282018;
  font: 600 13px/1.25 system-ui, sans-serif;
}
.plano-social-espacio span { font-weight: 400; margin-top: 2px; }
.plano-social-espacio:has(.plano-social-subdivisiones) { line-height: 1.1; padding: 2px 5px; }
.plano-social-subdivisiones { display: flex; gap: 4px; width: 100%; margin-top: 2px; }
.plano-social-subdivision {
  flex: 1; padding: 2px; font-size: 12px; border: 1px dashed #9a8064; background: #fff8ee;
}
.plano-social-espacio.circulacion { background: #eef1f4; border-color: #8796a5; color: #243344; }
.plano-social-comedor { width: 50%; aspect-ratio: 18 / 10; }
.plano-social-cocina { width: calc(100% * 10 / 36); aspect-ratio: 10 / 6; }
"""

NUCLEO = ("nucleo_vertical_2_escaleras_ascensor", "Dos escaleras y ascensor accesible")
COMEDOR = ("comedor_84_plazas", "Comedor de 84 plazas")
COCINA = ("cocina_office_servicio_y0", "Cocina con acceso exterior de servicio")

COLUMNAS_PB = (
    (
        ("vestuarios_hombres_mujeres", "Vestuarios"),
        ("duchas_hombres_mujeres_incluso_pmr", "Duchas con dotación accesible"),
        (
            "aseos_hombres_mujeres_visitas_incluso_pmr",
            "Aseos con dotación accesible y para visitas",
        ),
    ),
    (("pasillo_distribuidor_e_instalaciones", "Pasillo distribuidor e instalaciones"),),
    (
        ("recepcion_y_espera_visitas", "Recepción y espera de visitas"),
        NUCLEO,
        ("botiquin_primeros_auxilios_rd486", "Primeros auxilios"),
    ),
)
SUBDIVISIONES_PB = {
    "vestuarios_hombres_mujeres": ("Vestuarios de hombres", "Vestuarios de mujeres"),
    "duchas_hombres_mujeres_incluso_pmr": ("Duchas de hombres", "Duchas de mujeres"),
    "aseos_hombres_mujeres_visitas_incluso_pmr": ("Aseos de hombres", "Aseos de mujeres"),
}
COLUMNAS_P2 = (
    (("oficina_ingenieros_planta_abierta", "Oficina abierta de ingeniería"),),
    (
        ("salas_reuniones_grandes", "Salas de reuniones grandes"),
        ("sala_recursos_humanos_rrhh", "Recursos humanos"),
        ("salas_pequenas_recepcion_y_entrevistas", "Salas de recepción y entrevistas"),
    ),
    (
        ("pasillo_distribuidor_e_instalaciones_it_p2", "Distribuidor e instalaciones informáticas"),
        NUCLEO,
        ("sala_archivos_p2", "Archivo"),
        (
            "banos_hombres_mujeres_separados_y_pmr_p2",
            "Baños de hombres y mujeres, incluidos los accesibles",
        ),
    ),
)
COLUMNAS_P3 = (
    (
        ("puestos_y_despachos_direccion", "Puestos y despachos de dirección"),
        ("despachos_individuales_ingenieros_senior", "Despachos individuales de ingenieros sénior"),
    ),
    (
        ("area_economia_ade_finanzas", "Economía, Administración y Finanzas"),
        ("sala_apoyo_direccion_y_visitas", "Sala de apoyo a dirección y visitas"),
    ),
    (
        ("pasillo_distribuidor_y_reprografia_p3", "Distribuidor y reprografía"),
        NUCLEO,
        ("archivo_p3", "Archivo"),
        ("banos_p3_incluso_pmr", "Baños de planta, incluidos los accesibles"),
    ),
)


def _espacio(uso: tuple[str, str], superficies: dict, clase: str = "") -> str:
    """Renderiza una celda HTML del plano del bloque social con su superficie."""
    clave, nombre = uso
    if clave.startswith("pasillo_") or uso == NUCLEO:
        clase = "circulacion"
    divisiones = ""
    if clave in SUBDIVISIONES_PB:
        partes = "".join(
            f'<div class="plano-social-subdivision">{escape(parte)}</div>'
            for parte in SUBDIVISIONES_PB[clave]
        )
        divisiones = f'<div class="plano-social-subdivisiones">{partes}</div>'
    return (
        f'<div class="plano-social-espacio {clase}">{escape(nombre)}'
        f"<span>{superficies[clave]:g} m²</span>{divisiones}</div>"
    )


def render_planos_sociales(bloque: dict, *, nota_pb: str = "") -> str:
    """Dibuja la huella de cada planta y el reparto proporcional del programa."""
    niveles = bloque["desglose_plantas"]
    plantas = (
        ("PB", "Planta baja · Recepción y servicios", COLUMNAS_PB),
        (
            "P2_oficina_ingenieros_y_rrhh",
            "Segunda planta · Ingeniería y Recursos Humanos",
            COLUMNAS_P2,
        ),
        (
            "P3_direccion_ingenieros_senior_economia_ade_finanzas",
            "Tercera planta · Dirección, despachos y administración",
            COLUMNAS_P3,
        ),
    )
    vistas = []
    for clave, titulo, columnas in plantas:
        nivel = niveles[clave]
        superficies = nivel["usos_y_m2"]
        columnas_html = []
        anchos = []
        for columna in columnas:
            areas = [superficies[uso] for uso, _ in columna]
            anchos.append(f"{sum(areas):g}fr")
            filas = " ".join(f"{area:g}fr" for area in areas)
            espacios = "".join(_espacio(uso, superficies) for uso in columna)
            columnas_html.append(
                f'<div class="plano-social-columna" style="grid-template-rows:{filas}">{espacios}</div>'
            )

        anexos = ""
        nota = ""
        if clave == "PB":
            resumen = f"{nivel['huella_m2']:g} m² · Cuerpo de 36 × 20 m, comedor de 18 × 10 m y cocina de 10 × 6 m"
            nota = "<p>Las divisiones punteadas muestran usos separados. La superficie indicada corresponde al conjunto.</p>"
            if nota_pb:
                nota += f"<p>{escape(nota_pb)}</p>"
            anexos = _espacio(COMEDOR, superficies, "plano-social-comedor")
            anexos += _espacio(COCINA, superficies, "plano-social-cocina")
        else:
            resumen = f"{nivel['superficie_m2']:g} m² · 36 × 20 m · {nivel['puestos_diseno']} puestos de oficina"

        vistas.append(
            f'<article class="plano-social"><h3>{titulo}</h3><p>{resumen}</p>{nota}'
            f'<div class="plano-social-scroll" tabindex="0" role="region" aria-label="{titulo}">'
            '<div class="plano-social-dibujo">'
            f'<div class="plano-social-cuerpo" style="grid-template-columns:{" ".join(anchos)}">'
            f"{''.join(columnas_html)}</div>{anexos}</div></div></article>"
        )

    total = f"{bloque['superficie_construida_total_m2']:,.0f}".replace(",", ".")
    return (
        '<section class="planos-sociales" id="oficinas-y-servicios">'
        "<h2>Oficinas y servicios al personal por planta</h2>"
        f"<p>{total} m² construidos. "
        "Los recuadros con superficie indicada se dibujan en proporción al área asignada. "
        "La posición y las divisiones interiores son esquemáticas.</p>"
        f"{''.join(vistas)}</section>"
    )
