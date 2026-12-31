"""Contrasta el desequilibrio que deja la forja del cigüeñal con lo que corrige OP-130.

Registrar la medida de medir_equilibrado_ciguenal_fusion.py y calcular:
    scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_equilibrado_ciguenal.py --captura captura.json
Sin --captura repite el cálculo con la medida registrada.
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np

import almacen_datos as datos

ROOT = datos.ROOT
MEDIDA = ROOT / "data/definicion-piezas/resultados/equilibrado-ciguenal-fusion.json"
COMPATIBILIDAD = ROOT / "data/fabricacion/resultados/cierre-compatibilidad-fabricacion.json"
RESERVAS = ROOT / "data/fabricacion/resultados/presupuesto-reservas-ciguenal.json"
REQUISITOS = ROOT / "data/definicion-piezas/resultados/requisitos-completos-ciguenal.json"
RUTA = ROOT / "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
DEST = ROOT / "data/fabricacion/resultados/equilibrado-ciguenal.json"

ARCO_RADIO = 80.0
DIAMETRO = 8.0
FASES_DEG = (-30.0, -15.0, 0.0, 15.0, 30.0)
# Taladro de 35 mm: broca integral con vc = 80 m/min y fn = 0,15 mm/rev, y 2 s de posicionado.
VC_M_MIN, FN_MM, POSICIONADO_S = 80.0, 0.15, 2.0
# Semivariación entre brazos con el grado E: espesor +1,3/−0,7 mm y contorno (+1,7/−0,8)/2 por lado.
ESPESOR_E_MM, CONTORNO_E_MM = 1.0, 0.625
# Excentricidad residual de la centradora por masas, respecto a los contrapesos y sobre sus centros.
CENTRADO_MASAS_MM = 0.07
MUESTRAS = 200_000


def vector(x, y, z):
    """Desequilibrio en dos planos: fuerza y momento respecto al centro, por milímetro de x."""
    return np.array([y, z, x * y, x * z])


def minimo(funcion, semilla):
    """Mínimo de una función homogénea de grado cero sobre direcciones de dimensión cuatro."""
    rng = np.random.default_rng(semilla)
    w = rng.normal(size=(MUESTRAS, 4)) * ESCALA
    mejores = w[np.argsort(funcion(w))[:50]]
    for paso in (0.1, 0.03, 0.01, 0.003, 0.001):
        nube = np.repeat(mejores, 400, axis=0)
        nube = nube + rng.normal(size=nube.shape) * paso * np.abs(nube).max(axis=0)
        nube = np.vstack([mejores, nube])
        mejores = nube[np.argsort(funcion(nube))[:50]]
    return float(funcion(mejores).min())


# Pone fuerza y momento en la misma escala: los brazos quedan a unos 200 mm del centro.
ESCALA = np.array([1.0, 1.0, 1 / 200, 1 / 200])


def main():
    """Calcula el desequilibrio de cada causa y el mayor que admite la corrección."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captura", type=Path)
    captura = parser.parse_args().captura
    if captura:
        datos.save(MEDIDA, json.loads(captura.read_text(encoding="utf-8")))
    medida = datos.load(MEDIDA)
    equilibrado = datos.load(COMPATIBILIDAD, pointer="/D_equilibrado_OP_130")
    rho = equilibrado["densidad_g_mm3"]
    radial = datos.load(RESERVAS, pointer="/apoyos_y_munequillas_radial")
    masa_preforma = 1000 * datos.load(
        RESERVAS, pointer="/analisis_sin_centros_extremos/masa_preforma_kg"
    )
    criterio = next(
        c
        for c in datos.load(REQUISITOS)["criterios_adicionales"]
        if c["id"] == "equilibrado_dinamico"
    )
    ciclo = next(o for o in datos.load(RUTA)["operaciones"] if o["op"] == "OP-130")

    brazos = medida["brazos"]
    centros = np.array([sum(b["x_mm"]) / 2 for b in brazos])
    x0 = centros.mean()
    masas = np.array([b["volumen_mm3"] for b in brazos]) * rho

    t = medida["terminado"]
    y, z = (rho * v for v in t["estatico_mm4"])
    xy, xz = (rho * v for v in t["producto_x_mm5"])
    nominal = np.array([y, z, xy - x0 * y, xz - x0 * z])
    # Planos de corrección en el centro de las dos parejas extremas de brazos.
    semiluz = (centros[-2:].mean() - centros[:2].mean()) / 2

    def por_plano(u):
        """Módulo en cada plano extremo equivalente a una fuerza y un momento."""
        f, m = np.array(u[:2]), np.array(u[2:]) / semiluz
        return [round(float(np.hypot(*(f + s * m) / 2)), 1) for s in (-1, 1)]

    # Corrección: cinco taladros por arco, con la profundidad comprobada para Ø12 en las mismas fases.
    fondo = min(equilibrado["profundidad_comun_D12_por_desfase_mm"].values())
    tabique = 2 * (ARCO_RADIO - fondo) * math.sin(math.radians(7.5)) - DIAMETRO
    un_taladro = rho * math.pi * DIAMETRO**2 / 4 * (ARCO_RADIO * fondo - fondo**2 / 2)
    taladros = []
    for x, arco in zip(centros - x0, equilibrado["arcos"], strict=True):
        for fase in FASES_DEG:
            a = math.radians(arco["centro_angular_deg"] + fase)
            taladros.append(un_taladro * vector(x, math.cos(a), math.sin(a)))
    taladros = np.array(taladros)

    # Cada brazo se desvía hasta e del eje mecanizado, en cualquier dirección y sin relación entre sí.
    xs = centros - x0

    def soporte_descentrado(w):
        """Desequilibrio máximo por mm de desvío de los brazos."""
        f, m = w[:, None, :2], w[:, None, 2:]
        return (masas * np.linalg.norm(f + m * xs[:, None], axis=2)).sum(axis=1)

    def soporte_brazos(w):
        """Desequilibrio máximo por g·mm si cada brazo varía por su cuenta a lo largo de Z."""
        return np.abs(w[:, 1:2] + w[:, 3:4] * xs).sum(axis=1)

    def capacidad(w):
        return np.maximum(w @ taladros.T, 0).sum(axis=1)

    e_max = minimo(lambda w: (capacidad(w) - w @ nominal) / soporte_descentrado(w), 1)
    presupuesto = radial["variacion_entrada_mm"] + radial["localizacion_mm"]
    # Efecto de 1 mm de espesor y de 1 mm de contorno sobre el momento de un brazo.
    espesor = 15.5
    pared = max(abs(b["estatico_mm4"][1]) for b in brazos) * rho / espesor
    contorno = 0.0
    for linea in medida["contorno_brazo"]:
        p = np.array(linea)
        contorno += (np.hypot(*np.diff(p, axis=0).T) * (p[1:, 1] + p[:-1, 1]) / 2).sum()
    contorno = abs(contorno) * espesor * rho

    forma = ESPESOR_E_MM * pared + CONTORNO_E_MM * contorno

    def uso_forma(e):
        """Parte de la capacidad que gasta la forma si los ocho brazos se desvían en contra."""
        margen = minimo(
            lambda w: (capacidad(w) - w @ nominal - e * soporte_descentrado(w)) / soporte_brazos(w),
            2,
        )
        return round(forma / margen, 2)

    corte_s = 60 * fondo / (1000 * VC_M_MIN / (math.pi * DIAMETRO) * FN_MM)
    casos = {}
    for nombre, e in (
        ("centrado_por_masas", CENTRADO_MASAS_MM),
        ("localizacion", radial["localizacion_mm"]),
        ("localizacion_y_variacion_de_entrada", presupuesto),
    ):
        # Todos los brazos desviados igual: mínimo de taladros, empezando por los mejor orientados.
        u = e * masas.sum()
        minimos = {}
        for direccion, eje in (("hacia_contrapesos", 1), ("perpendicular", 0)):
            aporte = np.cumsum(np.sort(np.maximum(taladros[:, eje], 0))[::-1])
            n = int(np.searchsorted(aporte, u)) + 1 if aporte[-1] >= u else None
            minimos[direccion] = {
                "taladros_min": n,
                "corte_y_posicionado_s": n and round(n * (corte_s + POSICIONADO_S), 1),
            }
        casos[nombre] = {
            "descentrado_mm": e,
            "desequilibrio_total_g_mm": round(u),
            "por_plano_g_mm": round(u / 2),
            "uso_de_capacidad_por_forma_grado_E": uso_forma(e) if e < e_max else None,
            **minimos,
        }

    resultado = {
        "alcance": "Sólido rígido en dos planos. La capacidad compara los conjuntos completos de desequilibrios posibles y corregibles, no una suma escalar.",
        "medida": MEDIDA.relative_to(ROOT).as_posix(),
        "medida_sha256": datos.digest(MEDIDA),
        "limite_residual_por_plano_g_mm": criterio["desequilibrio_max_plano_g_mm"],
        "nominal_por_plano_g_mm": por_plano(nominal),
        "masa_en_piel_de_forja_kg": round(masas.sum() / 1000, 3),
        "correccion": {
            "diametro_mm": DIAMETRO,
            "profundidad_mm": fondo,
            "fases_deg": FASES_DEG,
            "taladros_disponibles": len(taladros),
            "tabique_entre_taladros_mm": round(tabique, 2),
            "por_taladro_g_mm": round(un_taladro, 1),
        },
        "descentrado_maximo_corregible_mm": round(e_max, 2),
        "descentrado_del_presupuesto_mm": round(presupuesto, 2),
        "variacion_de_forma_grado_E": {
            "supuesto": "Los ocho brazos se desvían a la vez con los signos más desfavorables.",
            "por_brazo_g_mm": round(forma),
            # El eje de masas se aparta del geométrico y ese desvío sale del remanente radial.
            "desvio_del_eje_de_masas_mm": round(len(brazos) * forma / masa_preforma, 2),
            "remanente_radial_mm": radial["remanente_mm"],
        },
        "casos": casos,
        "ciclo_OP130_proceso_s": ciclo["proceso_s"],
        "ciclo_OP130_estacion_s": ciclo["ciclo_estacion_s"],
    }
    datos.save(DEST, resultado)
    print(json.dumps(resultado, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
