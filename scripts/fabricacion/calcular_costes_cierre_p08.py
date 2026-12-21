"""Puente parcial P08 desde el cierre cov4 y sus complementos."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for carpeta in (
    "infra",
    "fabricacion",
    "plantilla",
    "distribucion_planta",
    "simulacion",
):
    sys.path.insert(0, str(ROOT / "scripts" / carpeta))

import almacen_datos as datos
import calcular_costes_cierre_plazo as cierre
import calcular_costes_complementarios as complementos
import calcular_costes_estanterias_manutencion as equipos
import calcular_costes_laboral as laboral
import comprobar_mandos_u45 as mandos
import conciliar_dotacion_p07 as dotacion_nomina
import conciliar_estructura_u45 as estructura
import costes_manutencion_u45 as manutencion
import cuadrante_anual_u45 as cuadrante
import dimensionar_relevistas_u45 as relevos
import estructura_ingenieria_u45 as ingenieria
import estructura_servicios_u45 as servicios
import valorar_dotacion_p07 as dotacion

DESTINO = ROOT / "data/costes/resultados/costes-cierre-p08-v300000.json"


def calcular():
    c = datos.load(cierre.DESTINO)
    comp = datos.load(complementos.DESTINO)
    lab = datos.load(cuadrante.COSTES_LABORAL)
    cuadr = datos.load(cuadrante.DESTINO)
    clave = cuadrante.ESCENARIOS_AUSENCIA[-1]
    aus = c["sustituciones_ausencias_cov4"][clave]
    roles = cuadr["escenarios"][cuadrante.escenario_cov4(clave)]["roles"]
    unit = lab["coste_unitario_por_grupo_2026"][laboral.ENCUADRE["manutencion"][1]][
        "coste_empresa_anual"
    ]
    nomina_anterior = roles["manutencion"]["personas_nomina"] * unit
    rel = relevos.calcular()
    extra_relevos = (
        rel["totales"]["incremento_coste_anual_reserva_eur"]
        - rel["grupos"]["conductores"]["incremento_nomina_reserva_eur"]
    )
    rel_familia = {
        "culata": rel["grupos"]["culata_lavado"]["incremento_nomina_reserva_eur"],
        "tapa": rel["grupos"]["tapa"]["incremento_nomina_reserva_eur"],
        "ciguenal": sum(
            v["incremento_nomina_reserva_eur"]
            for k, v in rel["grupos"].items()
            if k.startswith("cig_")
        ),
    }
    mando = mandos.calcular()["opciones"]["10"]
    ing = ingenieria.calcular()
    serv = servicios.calcular()
    man = manutencion.calcular()
    econ = man["economia"]
    dotaciones = dotacion.calcular()
    nominas = dotacion_nomina.calcular()["casos"]
    base = c["puente_desde_base_307"]["cierre_cov4_base"]["eur_ano"]
    deltas = aus["delta_sobre_cov4_a0_eur_ano_central"]
    familias = ("culata", "tapa", "ciguenal")
    plus = comp["partidas"]["plus_domingos_festivos"]
    # Oficina e ingeniería trabajan de día, de lunes a viernes: sin plus.
    diurnos = serv["p07"]["puestos_oficina_propios"] + ing["recomendacion"]["personas"]
    casos = {}
    for nombre, e in econ.items():
        automatico = nombre.startswith("automatico")
        # La base ya incluye cinco retráctiles a precio tripulado y sus licencias.
        flota = (
            equipos.RESIDUAL * equipos.COEF
            if nombre == "automatico_3_residuales"
            else 0
        )
        licencias = 0 if automatico else -5 * equipos.LICENCIA
        if automatico:
            flota -= 5 * equipos.RETRACTIL * equipos.COEF  # precio autónomo pendiente
        for limpieza in ("externa", "propia"):
            personas = nominas[nombre][limpieza]["nomina_propia_incluida_oficina"]
            formacion = round(
                (personas - comp["partidas"]["formacion"]["personas"])
                * sum(complementos.FORMACION_EUR_TRABAJADOR)
                / 2,
                2,
            )
            pasos = {
                "ausencias": deltas["total_planta"],
                "sustituir_nomina_manutencion": e["nomina_eur_ano"] - nomina_anterior,
                "relevistas_pausa_sin_conductores": extra_relevos,
                "mandos_10": mando["coste_anual_eur"],
                "ingenieria": ing["recomendacion"]["coste_laboral_eur"],
                "servicios_y_limpieza": serv["alternativas"][limpieza][
                    "coste_anual_parcial_eur"
                ],
                "flota_amortizacion": flota,
                "flota_licencias": licencias,
                "complementos": comp["complemento_eur_ano"]["base"],
                "ajuste_formacion_plantilla": formacion,
                "ajuste_plus_domingos_festivos": round(
                    (personas - diurnos - plus["personas"]) * plus["eur_persona_ano"], 2
                ),
            }
            total = round(base["total_planta"] + sum(pasos.values()), 2)
            propias = {
                f: round(base[f] + deltas[f] + rel_familia[f], 2) for f in familias
            }
            comun = round(total - sum(propias.values()), 2)
            casos[f"{nombre}_{limpieza}"] = {
                "pasos_eur_ano": pasos,
                "total_eur_ano": total,
                "plantilla_propia": personas,
                "dotacion_p07_inversion_eur": dotaciones[nombre],
                "prevencion_externa_sensibilidad_eur_ano": estructura.coste_prevencion(
                    personas
                ),
                "servicios_desglose_eur_ano": {
                    "nomina_propia": round(
                        serv["alternativas"][limpieza]["coste_anual_parcial_eur"]
                        - (
                            serv["limpieza"]["coste_externo_eur_sin_iva"]
                            if limpieza == "externa"
                            else 0
                        ),
                        2,
                    ),
                    "limpieza_externa": serv["limpieza"]["coste_externo_eur_sin_iva"]
                    if limpieza == "externa"
                    else 0,
                },
                "relevistas_asignados_familia_eur_ano": rel_familia,
                "familias_eur_ano_referencia": propias,
                "comun_y_diferenciales_no_asignados_eur_ano": comun,
                "familias_eur_pieza_buena_sin_comunes": {
                    f: round(v / 300000, 2) for f, v in propias.items()
                },
                "comun_eur_pieza_buena_sin_asignar": round(comun / 900000, 2),
                "total_eur_pieza_buena_media": round(total / 900000, 2),
                "capex_flota_referencia_eur": e["capex_comun_eur"]
                + (0 if automatico else 5 * equipos.RETRACTIL)
                + (equipos.RESIDUAL if nombre == "automatico_3_residuales" else 0),
                "capex_cinco_autonomas_pendiente": automatico,
                "sensibilidad_complementos_total_eur_ano": {
                    k: round(
                        total
                        - comp["complemento_eur_ano"]["base"]
                        - formacion
                        + v
                        + (personas - comp["partidas"]["formacion"]["personas"]) * tasa,
                        2,
                    )
                    for (k, v), tasa in zip(
                        comp["complemento_eur_ano"].items(),
                        (
                            complementos.FORMACION_EUR_TRABAJADOR[0],
                            sum(complementos.FORMACION_EUR_TRABAJADOR) / 2,
                            complementos.FORMACION_EUR_TRABAJADOR[1],
                        ),
                        strict=True,
                    )
                },
                "cumplimiento_programa": None,
            }
    return {
        "base_cierre_eur_ano": base,
        "casos": casos,
        "sensibilidad_complementos_eur_ano": comp["complemento_eur_ano"],
        "energia_proxy_eur_ano": comp["partidas"]["energia"]["eur_ano"],
        "formacion_inicial_eur": comp["partidas"]["formacion"][
            "inicial_unica_fuera_del_total_anual"
        ],
        "ingenieria_arranque": ing["arranque_unico"],
        "limites": [
            "La energía mantiene como aproximación la flota original; no representa consumo diferencial de cada variante.",
            "Las cinco autónomas no tienen precio: inversión y amortización omitidas; licencias conservadas.",
            "Los costes compartidos y complementos adicionales no se asignan por familia.",
            "Integración, obra, adaptaciones, soporte y formación específica pendientes de precio; no son cero. La dotación adicional se muestra como inversión sin amortizar.",
            "No se demuestra cumplimiento anual de las alternativas ni cobertura real de ausencias.",
            "La formación inicial y los recambios conservan la plantilla y maquinaria anteriores como aproximación.",
        ],
    }


def main():
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
