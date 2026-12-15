"""Costes anuales de preventivo externo, repuestos y consumibles de V300000."""

from pathlib import Path

import almacen_datos as datos
from calcular_costes_maquinaria_cnc import BCE_EUR_USD

CARPETA = Path(__file__).resolve().parents[2] / "data/costes/resultados"
DESTINO = CARPETA / "costes-mantenimiento-v300000.json"


def calcular() -> dict:
    def leer(nombre):
        return datos.load(CARPETA / f"costes-{nombre}-v300000.json")

    laboral = leer("laboral")["parametros_internos_nivel_1"]
    horas = laboral["mantenimiento_preventivo_h"]["fuera_turno_bloque_4_4"]
    cnc = leer("maquinaria-cnc")["complementos_4_2a"]["partidas"]
    especial = leer("maquinaria-especial")
    parque = especial["entradas"]["parque"]
    vmc = cnc["configuracion_vmc"]["unidades"]
    ejes = cnc["cuarto_eje"]["unidades"]
    equipos = {p["id"]: p["unidades"] for p in especial["base"]["lineas"] if p["id"] in parque}
    tornos = cnc["op20"]["unidades"] + equipos["OP-100"]
    taladros = equipos["OP-60/110"]
    manutencion = {p["id"]: p["cantidad"] for p in leer("estanterias-manutencion")["partidas"]}
    residuales = manutencion["tripulado_residual"]
    moviles = sum(manutencion[k] for k in (
        "ALM_5N_RETRACTIL", "TALLER_AL_HORIZ", "TALLER_FE_HORIZ", "TERMICO_OP80", "CUL01_CELDA"
    ))
    cobertura = datos.load(CARPETA.parents[1] / "fabricacion/resultados/cobertura-turno-u45.json")
    plan = cobertura["mantenimiento"]["plan_preventivo_estimado"]
    valorados = {
        "CNC Aluminio": vmc,
        "CNC y CBN Acero": tornos + taladros + equipos["OP-30-50"] + equipos["OP-90"],
        "Lavadoras": equipos["CUL-03"] + equipos["TAP-03"] + equipos["OP-120"],
        "Inducción": equipos["OP-70"], "Hornos": equipos["OP-80"],
        "Equilibradoras": equipos["OP-130"], "AGV/AMR": moviles, "Equipos tripulados": residuales,
    }
    for fila in plan["familias"]:
        cantidad = next(n for grupo, n in valorados.items() if fila["familia"].startswith(grupo))
        if cantidad != fila["unidades"]:
            raise ValueError(f"El parque valorado no cubre el preventivo de {fila['familia']}")
    if horas != plan["horas_fuera_turno_anuales"] or sum(valorados.values()) != plan["activos_totales"]:
        raise ValueError("El preventivo del Bloque 2 o los activos difieren del plan de cobertura")
    cambio = BCE_EUR_USD["2026-12-07"]
    escenarios = {}
    for i, extremo in enumerate(("min", "max")):
        partidas = {}

        def linea(grupo, nombre, unidades, cantidad, frecuencia, precio):
            grupo_datos = partidas.setdefault(grupo, {"lineas": {}})
            anual = unidades * cantidad * frecuencia
            grupo_datos["lineas"][nombre] = {
                "unidades": unidades, "cantidad_por_intervencion": cantidad,
                "intervenciones_ano": frecuencia, "eur_unitario": precio,
                "cantidad_anual": round(anual, 6), "eur_ano": round(anual * precio, 2),
            }

        tarifa = (50, 75)[i]
        linea("preventivo_externo", "con_capex", 1, horas, 1, tarifa)
        renovacion = 1 / (5, 3)[i]
        linea("repuestos", "kit_filtro_estandar", vmc + tornos + taladros, 1, renovacion, 499.95 / cambio)
        linea("repuestos", "aceite_hrt450_l", ejes, 4.16, 0.5, 99.95 / 3.78 / cambio)
        linea("repuestos", "rueda_contrapesada", residuales, 2, (0.5, 1)[i], 582.26 / cambio)
        linea("portaherramientas", "bt40", vmc + taladros, 30, renovacion, (43, 55.88)[i])
        linea("portaherramientas", "bot", tornos, 12, renovacion, (364.97, 404.95)[i] / cambio)
        for nombre, unidades, litros in (("vmc", vmc, 360), ("torno", tornos, 208), ("taladrado", taladros, 208)):
            linea("taladrina", nombre + "_l", unidades, litros * (0.05, 0.10)[i],
                  (2, 3)[i], 172.48 / 20)
        for puesto, litros in (("CUL-03", 1480), ("TAP-03", 500), ("OP-120", 780)):
            linea("lavado", puesto, parque[puesto], litros * (0.02, 0.06)[i],
                  (4, 12)[i], 82.89 / 20)
        for partida in partidas.values():
            partida["eur_ano"] = round(sum(x["eur_ano"] for x in partida["lineas"].values()), 2)
        total = round(sum(p["eur_ano"] for p in partidas.values()), 2)
        escenarios[extremo] = {
            "partidas": partidas,
            "eur_ano": total,
        }
    return {
        "nivel": 3, "fecha_consulta": "2026-12-12",
        "alcance": "Preventivo externo de todo el parque valorado y cesta parcial de reposición.",
        "activos_plan": plan["activos_totales"],
        "activos_plan_con_capex": valorados,
        "escenarios": escenarios,
    }


if __name__ == "__main__":
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
