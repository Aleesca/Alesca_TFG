"""Mide la tolerancia a bajas simultáneas por grupo y zona."""

from __future__ import annotations

import argparse
from itertools import product

import almacen_datos as datos
import ensayar_capacidad_reparto as ensayo
import reparto as diseno

DESTINO = "data/fabricacion/resultados/ensayo-ausencias.json"
DESTINO_NIVEL0 = "data/fabricacion/resultados/ensayo-ausencias-nivel0.json"


def ejecutar(*, nivel0, procesos):
    piezas = 1800 if nivel0 else 36_000
    semillas = ensayo.SEMILLAS[:1] if nivel0 else ensayo.SEMILLAS_BAJAS
    casos = {}
    tolerancias = {g: 0 for g in diseno.DOTACION}

    def medir(bajas):
        pendientes = {
            diseno.clave_bajas(caso): {g: n - caso.get(g, 0) for g, n in diseno.DOTACION.items()}
            for caso in bajas
            if diseno.clave_bajas(caso) not in casos
        }
        if pendientes:
            print(f"{len(pendientes)} dotaciones × {len(semillas)} semillas", flush=True)
            casos.update(
                ensayo.correr_casos(
                    pendientes,
                    piezas,
                    semillas,
                    cadencia_evaluacion=diseno.CADENCIA,
                    procesos=procesos,
                )
            )

    paso = 1 if nivel0 else 4
    pendientes = list(diseno.DOTACION)

    # La dotación cero impide completar la ruta y el ensayo no podría vaciarse.
    # Se busca el primer fallo en cada dirección, por lotes de tamaño acotado.
    for inicio in range(1, max(diseno.DOTACION.values()), paso):
        individuales = [
            {g: baja}
            for g in pendientes
            for baja in range(inicio, min(inicio + paso, diseno.DOTACION[g]))
        ]
        medir([{}, *individuales])
        if not nivel0 and not casos["referencia"]["sostiene_admision"]:
            raise ValueError("La dotación de referencia no sostiene la admisión")
        siguiente = []
        for g in pendientes:
            tope = min(inicio + paso, diseno.DOTACION[g])
            for baja in range(inicio, tope):
                if not casos[diseno.clave_bajas({g: baja})]["sostiene_admision"]:
                    break
                tolerancias[g] = baja
            else:
                if not nivel0 and tope < diseno.DOTACION[g]:
                    siguiente.append(g)
        pendientes = siguiente
        if not pendientes:
            break

    if nivel0:
        medir([{"CUL": 1, "TAP": 1}, {"CIG_OP20_60_110": 1, diseno.GRUPOS_CIG[-1]: 1}])
    else:
        print(f"Tolerancias individuales: {tolerancias}", flush=True)
        medir(
            dict(zip(grupos, bajas, strict=True))
            for grupos in (diseno.GRUPOS_AL, diseno.GRUPOS_CIG)
            for bajas in product(*(range(tolerancias[g] + 1) for g in grupos))
            if sum(n > 0 for n in bajas) > 1
        )
    informe = {
        "semillas_comunes": list(semillas),
        "tolerancia_individual_bajas": tolerancias,
        "grupos_evaluacion_conjunta": {
            "aluminio": list(diseno.GRUPOS_AL),
            "ciguenal": list(diseno.GRUPOS_CIG),
        },
        "casos": casos,
    }
    destino = DESTINO_NIVEL0 if nivel0 else DESTINO
    datos.save(destino, informe, ensure_ascii=False, indent=2)
    if nivel0:
        assert datos.load(destino)["casos"].keys() == casos.keys()
        datos.unlink(destino)
    return informe


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true")
    parser.add_argument("--procesos", type=int, default=16)
    args = parser.parse_args()
    ejecutar(nivel0=args.nivel0, procesos=args.procesos)
