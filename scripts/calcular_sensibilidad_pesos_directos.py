"""Sensibilidad de los quince pesos directos, sin elegir emplazamiento."""

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BALANCE = "results/emplazamiento/balance-criterios.json"
ENCAJE = "results/emplazamiento/encaje-magaz.json"
ENVOLVENTE = "results/emplazamiento/envolvente-planta-preliminar.json"
INFRA = "data/emplazamiento/infraestructuras-inmuebles.json"
MATRIZ = "data/emplazamiento/comparacion-criterios.json"
SALIDA = "results/emplazamiento/sensibilidad-pesos-directos.json"
CAMBIOS = (-0.2, -0.1, 0.1, 0.2)
PARCELAS = (
    "ESP-CYL-01",
    "ESP-CYL-02",
    "ESP-ARA-01",
    "ESP-ARA-03",
    "ESP-GAL-01",
    "ESP-GAL-03",
)


def perturbar(pesos, criterio, cambio):
    """Multiplica un peso y reparte el resto para que la suma siga siendo uno."""
    anterior = pesos[criterio]
    nuevo = anterior * (1 + cambio)
    if not 0 < nuevo < 1 or anterior >= 1:
        raise ValueError("Perturbación fuera del intervalo de pesos")
    factor = (1 - nuevo) / (1 - anterior)
    return {k: nuevo if k == criterio else v * factor for k, v in pesos.items()}


def cotas(pesos, notas):
    """Suma los extremos de cada nota por su peso, sin imputar un punto medio."""
    inferior = superior = 0.0
    for criterio, peso in pesos.items():
        bajo, alto = notas[criterio]
        inferior += peso * bajo
        superior += peso * alto
    return inferior, superior


def cargar_balance(balance):
    """Lee pesos y notas del balance vigente y contrasta sus cotas guardadas."""
    elegido = balance.get("emplazamiento_elegido")
    if elegido is not None and elegido.get("espacio_id") != "ESP-CYL-01":
        raise ValueError("La elección registrada no es la variante de Magaz")
    filas = balance["parcelas"]
    if [fila["espacio_id"] for fila in filas] != list(PARCELAS):
        raise ValueError("El balance no conserva las seis parcelas comparadas")
    pesos = {detalle["criterio"]: detalle["peso"] for detalle in filas[0]["detalle"]}
    if len(pesos) != 15 or not math.isclose(sum(pesos.values()), 1, abs_tol=1e-9):
        raise ValueError("Se requieren quince pesos directos que sumen uno")
    notas = {}
    for fila in filas:
        detalle = {item["criterio"]: item for item in fila["detalle"]}
        if set(detalle) != set(pesos) or any(
            not math.isclose(detalle[nombre]["peso"], peso, abs_tol=1e-12)
            for nombre, peso in pesos.items()
        ):
            raise ValueError("Pesos distintos entre parcelas")
        notas[fila["espacio_id"]] = {
            nombre: tuple(detalle[nombre]["nota_o_intervalo"]) for nombre in pesos
        }
        calculada = cotas(pesos, notas[fila["espacio_id"]])
        guardada = tuple(fila["intervalo_balance_0_100"])
        if any(
            not math.isclose(a, b, abs_tol=1e-9)
            for a, b in zip(calculada, guardada, strict=True)
        ):
            raise ValueError("La cota recalculada no reproduce el balance")
    return pesos, notas


def lider_inferior(cotas_parcela):
    """Devuelve la parcela de mayor cota inferior; empata si hay más de una."""
    mejor = max(par[0] for par in cotas_parcela.values())
    return sorted(espacio for espacio, par in cotas_parcela.items() if par[0] == mejor)


def domina(cotas_parcela, espacio):
    """Indica si la cota inferior de un espacio supera las superiores ajenas."""
    return all(
        cotas_parcela[espacio][0] > par[1]
        for otro, par in cotas_parcela.items()
        if otro != espacio
    )


def sensibilidad(pesos, notas):
    """Recorre ±10 % y ±20 % de cada peso y conserva el orden de las cotas."""
    base = {espacio: cotas(pesos, notas[espacio]) for espacio in PARCELAS}
    lider_base = lider_inferior(base)
    casos = []
    for criterio in pesos:
        for cambio in CAMBIOS:
            nuevos = perturbar(pesos, criterio, cambio)
            if not math.isclose(sum(nuevos.values()), 1, abs_tol=1e-9):
                raise ValueError("La renormalización no conserva la suma")
            actual = {espacio: cotas(nuevos, notas[espacio]) for espacio in PARCELAS}
            lider = lider_inferior(actual)
            casos.append(
                {
                    "criterio": criterio,
                    "variacion": cambio,
                    "peso_perturbado": nuevos[criterio],
                    "cotas": {espacio: list(actual[espacio]) for espacio in PARCELAS},
                    "maxima_cota_inferior": lider,
                    "misma_lider_que_el_escenario_base": lider == lider_base,
                    "cota_inferior_supera_las_demas_superiores": (
                        len(lider) == 1 and domina(actual, lider[0])
                    ),
                }
            )
    return {
        "regla": (
            "Cada peso directo se multiplica por 0,8, 0,9, 1,1 o 1,2 y el resto "
            "se reescala con (1 - peso nuevo) / (1 - peso anterior). La propuesta "
            "sigue siendo la mayor cota inferior del escenario base."
        ),
        "escenario_base": {
            "cotas": {espacio: list(base[espacio]) for espacio in PARCELAS},
            "maxima_cota_inferior": lider_base,
            "cota_inferior_supera_las_demas_superiores": (
                len(lider_base) == 1 and domina(base, lider_base[0])
            ),
        },
        "casos": casos,
        "resumen": {
            "casos": len(casos),
            "casos_con_la_misma_lider": sum(
                caso["misma_lider_que_el_escenario_base"] for caso in casos
            ),
            "casos_con_separacion_estricta": sum(
                caso["cota_inferior_supera_las_demas_superiores"] for caso in casos
            ),
        },
    }


def _uso(infra, espacio):
    fila = next(item for item in infra["inmuebles"] if item["id"] == espacio)
    texto = json.dumps(
        {
            "uso_publicado": fila["uso_publicado"],
            "infraestructuras": fila["infraestructuras"],
            "hechos_que_distinguen": fila.get("hechos_que_distinguen", []),
        },
        ensure_ascii=False,
    ).lower()
    return fila, texto


def veredictos(infra, matriz, encaje, envolvente):
    """Aplica el cierre a la evidencia ya registrada, sin añadir comprobaciones."""
    residuos = {
        parcela["espacio_id"]: next(
            item
            for item in parcela["evaluaciones"]
            if item["criterio"] == "Gestión de residuos"
        )
        for parcela in matriz["parcelas"]
    }
    parcelarios = []
    for espacio in PARCELAS:
        fila, texto = _uso(infra, espacio)
        if "prohib" in texto:
            raise ValueError(f"El registro de {espacio} contiene una prohibición")
        electricidad = fila["infraestructuras"]["electricidad"].get("valor")
        agua = fila["infraestructuras"]["agua"].get("valor")
        if not electricidad or not agua or "evidencia" not in residuos[espacio]:
            raise ValueError(f"Falta red o gestor publicado en {espacio}")
        parcelarios.append(
            {
                "espacio_id": espacio,
                "uso_publicado": fila["uso_publicado"]["valor"],
                "A-01": "cumplimiento",
                "A-03": "cumplimiento",
                "A-04": "cumplimiento",
                "A-05": "cumplimiento",
                "A-07": "cumplimiento",
            }
        )
    rectangular = encaje["cota_nave_rectangular"]
    if not (
        rectangular["rectangulo_unico_descartado_bajo_hipotesis"]
        and rectangular["cota_superior_giro_libre_m2"]
        < rectangular["nave_minima_requerida_m2"]
    ):
        raise ValueError("La nave rectangular no queda incompatible")
    verificaciones = encaje["verificaciones"]
    adicional = encaje["balance_m2"]["adicional_cubierto"]
    if not (
        verificaciones["contencion_y_retranqueos_nave"]
        and verificaciones["almacen_en_nave"]
        and verificaciones["sin_solape_nave_camiones_rodado_personal"]
        and encaje["configuracion"]["funciones_adicionales_m2"][0]
        <= adicional
        <= encaje["configuracion"]["funciones_adicionales_m2"][1]
        and encaje["configuracion"]["ancho_circuito_m"] == 4.5
        and encaje["configuracion"]["radio_exterior_estudio_m"] == 14.5
    ):
        raise ValueError("El encaje escalonado no sostiene el cumplimiento")
    escenarios = (
        envolvente["escenario_referencia_entregas_continuadas"],
        envolvente["sensibilidad_entregas_interrumpidas"],
    )
    individuales = {
        fila["espacio_id"]
        for escenario in escenarios
        for fila in escenario["contraste_parcelas"]
        if fila["espacio_id"] in ("ESP-CYL-02", "ESP-GAL-01")
        and fila["cabe_cota_minima_A"] is False
        and fila["techo_efectivo_planta_baja_m2"] < 7451.06
    }
    if individuales != {"ESP-CYL-02", "ESP-GAL-01"}:
        raise ValueError("Falta el descarte de los lotes individuales")
    return {
        "propuesta": {
            "configuracion": "variante escalonada de Magaz A.2",
            "espacio_id": "ESP-CYL-01",
            "parcelas": ["M2-10", "M2-11", "M2-12"],
            "veredictos": {
                "A-01": "cumplimiento",
                "A-02": "cumplimiento",
                "A-03": "cumplimiento",
                "A-04": "cumplimiento",
                "A-05": "cumplimiento",
                "A-06": "cumplimiento",
                "A-07": "cumplimiento",
            },
        },
        "parcelas_comparadas": parcelarios,
        "configuraciones_incompatibles": [
            {
                "configuracion": "nave rectangular de Magaz A.2",
                "espacio_id": "ESP-CYL-01",
                "requisito": "A-02",
                "veredicto": "incompatibilidad",
                "cota_superior_giro_libre_m2": rectangular[
                    "cota_superior_giro_libre_m2"
                ],
                "nave_minima_requerida_m2": rectangular["nave_minima_requerida_m2"],
            },
            {
                "configuracion": "Ircio 14.14, lote individual",
                "espacio_id": "ESP-CYL-02",
                "requisito": "A-02",
                "veredicto": "incompatibilidad",
            },
            {
                "configuracion": "PLISAN LE-3.6, lote individual",
                "espacio_id": "ESP-GAL-01",
                "requisito": "A-02",
                "veredicto": "incompatibilidad",
            },
        ],
        "sin_ensayo_geometrico_de_A-02": ["ESP-ARA-01", "ESP-ARA-03", "ESP-GAL-03"],
    }


def calcular(balance, infra, matriz, encaje, envolvente):
    """Reúne veredictos y sensibilidad y conserva la elección ya aceptada."""
    pesos, notas = cargar_balance(balance)
    ambiental = next(
        detalle
        for detalle in balance["parcelas"][0]["detalle"]
        if detalle["criterio"] == "Restricciones medioambientales"
    )
    if ambiental["nota_o_intervalo"] != [0, 100] or not math.isclose(
        ambiental["peso"], 0.01942, abs_tol=1e-12
    ):
        raise ValueError("El intervalo ambiental vigente no se conserva")
    resultado = {
        "estado": "sensibilidad_de_pesos_con_eleccion_aceptada",
        "emplazamiento_elegido": balance.get("emplazamiento_elegido"),
        "veredictos": veredictos(infra, matriz, encaje, envolvente),
        "sensibilidad": sensibilidad(pesos, notas),
    }
    lider = resultado["sensibilidad"]["escenario_base"]["maxima_cota_inferior"]
    if lider != ["ESP-CYL-01"]:
        raise ValueError("La cota inferior del escenario base no es Magaz")
    if resultado["veredictos"]["propuesta"]["espacio_id"] != lider[0]:
        raise ValueError("La propuesta no coincide con la cota inferior")
    return resultado


def main():
    """Archiva la sensibilidad y los veredictos sin modificar el balance."""
    entradas = {
        BALANCE: json.loads((ROOT / BALANCE).read_text(encoding="utf-8")),
        ENCAJE: json.loads((ROOT / ENCAJE).read_text(encoding="utf-8")),
        ENVOLVENTE: json.loads((ROOT / ENVOLVENTE).read_text(encoding="utf-8")),
        INFRA: json.loads((ROOT / INFRA).read_text(encoding="utf-8")),
        MATRIZ: json.loads((ROOT / MATRIZ).read_text(encoding="utf-8")),
    }
    resultado = calcular(
        entradas[BALANCE],
        entradas[INFRA],
        entradas[MATRIZ],
        entradas[ENCAJE],
        entradas[ENVOLVENTE],
    )
    resultado["huellas_sha256"] = {
        path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for path in (
            BALANCE,
            ENCAJE,
            ENVOLVENTE,
            INFRA,
            MATRIZ,
            Path(__file__).relative_to(ROOT).as_posix(),
        )
    }
    (ROOT / SALIDA).write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
