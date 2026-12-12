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
    tornos = cnc["op20"]["unidades"] + sum(
        p["unidades"] for p in especial["base"]["lineas"] if p["id"] == "OP-100"
    )
    residuales = next(
        p["cantidad"] for p in leer("estanterias-manutencion")["partidas"]
        if p["id"] == "tripulado_residual"
    )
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

        linea("preventivo_externo", "horas", 1, horas, 1, (50, 75)[i])
        renovacion = 1 / (5, 3)[i]
        linea("repuestos", "kit_filtro_estandar", vmc + tornos, 1, renovacion, 499.95 / cambio)
        linea("repuestos", "aceite_hrt450_l", ejes, 4.16, 0.5, 99.95 / 3.78 / cambio)
        linea("repuestos", "rueda_contrapesada", residuales, 2, (0.5, 1)[i], 582.26 / cambio)
        linea("portaherramientas", "bt40", vmc, 30, renovacion, (43, 55.88)[i])
        linea("portaherramientas", "bot", tornos, 12, renovacion, (364.97, 404.95)[i] / cambio)
        for nombre, unidades, litros in (("vmc", vmc, 360), ("torno", tornos, 208)):
            linea("taladrina", nombre + "_l", unidades, litros * (0.05, 0.10)[i],
                  (2, 3)[i], 172.48 / 20)
        for puesto, litros in (("CUL-03", 1480), ("TAP-03", 500), ("OP-120", 780)):
            linea("lavado", puesto, parque[puesto], litros * (0.02, 0.06)[i],
                  (4, 12)[i], 82.89 / 20)
        for partida in partidas.values():
            partida["eur_ano"] = round(sum(x["eur_ano"] for x in partida["lineas"].values()), 2)
        escenarios[extremo] = {
            "partidas": partidas,
            "eur_ano": round(sum(p["eur_ano"] for p in partidas.values()), 2),
        }
    return {
        "nivel": 3, "fecha_consulta": "2026-12-12",
        "alcance": "Preventivo externo completo y cesta parcial. Lavado sin CAPEX de lavadoras.",
        "escenarios": escenarios,
    }


if __name__ == "__main__":
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
