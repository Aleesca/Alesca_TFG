"""Puestos directos por turno del diseño con buffers finitos."""

CADENCIA = 54.5
ZONAS_CIG = {
    "CIG_OP20_60_110": (
        5,
        ("centradora_OP15", "torno_pistas_OP20", "centro_taladrado_OP60_110"),
    ),
    "CIG_OP10_120_130_140": (
        7,
        (
            "recepcion_ciguenal",
            "desbarbado_lavado_OP120",
            "equilibradora_OP130",
            "control_final_OP140",
        ),
    ),
    "CIG_OP30_50": (2, ("turn_mill_OP30_40_50",)),
    "CIG_OP90_100": (2, ("rectificadora_cbn_OP90", "torno_extremos_OP100")),
    "CIG_OP70_80": (2, ("celda_induccion_OP70", "horno_revenido_OP80")),
}

ZONA_POR_RECURSO = {r: g for g, (_, recursos) in ZONAS_CIG.items() for r in recursos}
# Cuadrillas de la culata, cada una con máquinas contiguas: personas y, por recurso, la cuadrilla
# que atiende a partir de cada unidad.
CUADRILLAS_CUL = {"norte": 7, "sur": 8, "cierres": 9, "acabado": 17}
MAQUINAS_CUADRILLA_CUL = {
    "CUL-01-BRUTO": ((0, "norte"),),
    "CUL-01-A": ((0, "sur"), (14, "norte")),
    "CUL-01-CIERRES": ((0, "cierres"),),
    "banco_culata": ((0, "acabado"),),
    "metrologia_culata": ((0, "acabado"),),
}
# De dónde sale cada persona que falta en la culata: primero, de donde menos se nota.
AJUSTE_CUADRILLAS_CUL = ("cierres", "acabado", "norte", "sur")
DOTACION = {
    "CUL": sum(CUADRILLAS_CUL.values()),
    "TAP": 13,
    "recepcion_comun": 8,
    "lavado_culata": 2,
    **{g: n for g, (n, _) in ZONAS_CIG.items()},
}
# Zonas en las que cada persona atiende su máquina y solo cubre la otra si falta su compañera.
ZONAS_PUESTO_FIJO = ("CIG_OP90_100",)
GRUPOS_AL = tuple(g for g in DOTACION if g not in ZONAS_CIG)
GRUPOS_CIG = tuple(ZONAS_CIG)
REC_POR_ROL = DOTACION["recepcion_comun"] // 2
PUESTOS_DIRECTOS = {
    "culata": DOTACION["CUL"] + DOTACION["lavado_culata"] + REC_POR_ROL,
    "tapa": DOTACION["TAP"] + REC_POR_ROL,
    "ciguenal": sum(DOTACION[g] for g in ZONAS_CIG),
}

GRUPO_POR_SUBPUESTO = {
    "CUL_LAV": "lavado_culata",
    "CUL_REC": "recepcion_comun",
    "TAP_REC": "recepcion_comun",
    "CUL_OP": "CUL",
    "TAP_OP": "TAP",
    "CIG_TERM": "CIG_OP70_80",
    **{g: g for g in ZONAS_CIG},
}


def clave_bajas(bajas):
    """Identifica la dotación efectiva, incluso tras coberturas equivalentes."""
    return ",".join(f"{g}={bajas[g]}" for g in DOTACION if bajas.get(g)) or "referencia"


def subpuestos_directos():
    """Un puesto térmico con entrega presencial dentro de la zona OP-70/80."""
    return {
        "culata": (
            ("CUL_LAV", DOTACION["lavado_culata"], True, "LAV"),
            ("CUL_REC", REC_POR_ROL, False, "REC-AL"),
            ("CUL_OP", DOTACION["CUL"], False, "CUL"),
        ),
        "tapa": (
            ("TAP_REC", REC_POR_ROL, False, "REC-AL"),
            ("TAP_OP", DOTACION["TAP"], False, "TAP"),
        ),
        "ciguenal": (
            ("CIG_TERM", 1, True, "OP-70/80"),
            *(
                (
                    g,
                    n - int(g == "CIG_OP70_80"),
                    False,
                    "OP-70/80" if g == "CIG_OP70_80" else "CIG",
                )
                for g, (n, _) in ZONAS_CIG.items()
            ),
        ),
    }
