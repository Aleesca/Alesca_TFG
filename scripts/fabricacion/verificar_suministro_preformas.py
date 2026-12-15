"""Deriva reservas y controles nominales de recepción, sin declarar lotes conformes."""

import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite
from modelo_rechazo_produccion import binomial_cdf

ROOT = Path(__file__).resolve().parents[2]
SPEC = "data/fabricacion/suministro-preformas.json"
OUT = "data/definicion-piezas/resultados/suministro-preformas.json"
COSTES = "data/costes/resultados/costes-preformas-v300000.json"
CIERRE = "data/fabricacion/resultados/cierre-capacidad-u45.json"
RUTA_CIGUENAL = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RENDIMIENTO = "data/fabricacion/fuentes/rendimiento-produccion.json"


def sensibilidad_probeta_op10(
    coladas,
    *,
    precio,
    operario_s,
    entradas_requeridas,
    brutas_que_caben,
    muestras,
    buenas,
    rechazo,
    rechazo_superior,
):
    """Efecto de sacrificar en OP-10 una preforma propia por colada.

    Con reposición se compra una más por colada y la ruta recibe las mismas
    entradas. Sin reposición cada probeta ocupa una de las entradas que caben.
    """
    entran = brutas_que_caben - coladas
    rechazos_admisibles = entran - buenas - muestras
    return {
        "coladas": coladas,
        "con_reposicion": {
            "compra_total_preformas": entradas_requeridas + coladas,
            "coste_adicional_eur_ano": {
                k: round(coladas * v, 2) for k, v in precio.items()
            },
            "horas_OP10_adicionales": round(coladas * operario_s / 3600, 2),
        },
        "sin_reposicion": {
            "margen_entregables_esperado": math.floor(entran * (1 - rechazo))
            - muestras
            - buenas,
            "probabilidad_eta_puntual": binomial_cdf(
                rechazos_admisibles, entran, rechazo
            ),
            "probabilidad_p_U": binomial_cdf(
                rechazos_admisibles, entran, rechazo_superior
            ),
        },
    }


def _probeta_op10(read):
    """Filas por número de coladas con los lotes, precio y capacidad registrados."""
    costes = read(COSTES)["familias"]["ciguenal"]["preforma_conformada"]
    cierre = read(CIERRE)["balance_anual"]["por_familia"]["CIG"]
    calidad = read(RENDIMIENTO)["modelo_estadistico"]
    op10 = next(o for o in read(RUTA_CIGUENAL)["operaciones"] if o["op"] == "OP-10")
    lotes = costes["servicios_origen_frecuencias"]["lotes_anuales_referencia"]
    return {
        "supuesto_adoptado": "Probeta o cupón testigo aportado por el forjador; sin precio valorado, pendiente de oferta.",
        "alternativa": "Una preforma propia sacrificada por colada o carga, con los lotes de referencia y su sensibilidad.",
        "filas": [
            sensibilidad_probeta_op10(
                n,
                precio={k: costes[k]["eur_preforma"] for k in ("min", "base", "max")},
                operario_s=op10["operario_s"],
                entradas_requeridas=cierre["requerido"]["p_U"]["entradas"],
                brutas_que_caben=cierre["brutas_al_takt"],
                muestras=cierre["muestras_destructivas"],
                buenas=calidad["buenas_por_familia"],
                rechazo=calidad["rechazo_estimado"],
                rechazo_superior=calidad["rechazo_limite_superior"],
            )
            for n in (0, 1, lotes // 2, lotes, lotes * 2)
        ],
    }


def main():
    """Contrasta la especificación nominal con sus registros y publica los límites."""

    def read(path):
        return _datos_sqlite.load(ROOT / path)

    spec = read(SPEC)
    study = read(spec["datos_geometria"])
    read(spec["fuentes"])
    geometry = read("data/definicion-piezas/resultados/radios-culata-fusion.json")
    read("data/definicion-piezas/resultados/estudio-fabricacion-calculos.json")
    assert geometry["preforma_contiene_revision"]
    assert all(r["criterio_nominal_035_satisfecho"] for r in geometry["interfaces"])
    controls = []
    u = spec["recepcion_comun"]["U_dimension_max_mm"]
    for item in study["presupuestos_mm"]:
        variations = item["variacion_desfavorable"]
        incoming = {
            k: v
            for k, v in variations.items()
            if k in {"suministro", "prenucleo", "descentrado"}
        }
        process = {k: v for k, v in variations.items() if k not in incoming}
        remaining = item["reserva"] - sum(incoming.values())
        finish = item["acabado_asignado"]
        margin = remaining - sum(process.values()) - item["saneado_minimo"] - finish
        assert margin >= -1e-12
        assert all(v >= u for v in incoming.values())
        controls.append(
            {
                "zona": item["id"],
                "reserva_nominal_mm": item["reserva"],
                "maximos_variacion_entrada_mm": incoming,
                "cuotas_proceso_no_imputables_al_proveedor_mm": process,
                "reserva_minima_entrada_mm": remaining,
                "maximo_defecto_stock_medido_con_U005_mm": sum(incoming.values()) - u,
                "minimo_stock_medido_con_U005_mm": remaining + u,
                "saneado_minimo_mm": item["saneado_minimo"],
                "acabado_asignado_mm": finish,
                "margen_presupuesto_mm": margin,
                "regla": "Verificar también cada partida y su propia incertidumbre; la suma no permite compensar el incumplimiento de prenúcleo/descentrado. mm normales o radiales según zona; máximos se aplican al valor absoluto en ambos sentidos.",
            }
        )
    aluminium = spec["culata"]["objetivos_propiedades"]
    assert (
        aluminium["Rp02_min_MPa"]
        >= 2 * study["culata_util"]["limite_compresion_elegido_MPa"]
    )
    result = {
        "revision": spec["revision"],
        "estado": spec["estado"],
        "controles_reserva": controls,
        "criba_Rp02_culata_MPa": 2
        * study["culata_util"]["limite_compresion_elegido_MPa"],
        "limite_cribas": "Objetivos de suministro, no resistencia demostrada de piezas, contacto, fatiga o servicio.",
        "probeta_OP10_ciguenal": _probeta_op10(read),
        "sin_medidas_fisicas": True,
        "suministro_cualificado": False,
    }
    _datos_sqlite.save(
        ROOT / OUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(
        json.dumps(
            {
                "archivo": OUT,
                "zonas": len(controls),
                "margen_min_mm": min(c["margen_presupuesto_mm"] for c in controls),
                "suministro_cualificado": False,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
