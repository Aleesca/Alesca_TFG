"""Campañas A/B emparejadas de PlantaSim, sin trazas de escena."""

import argparse
import hashlib
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

import almacen_datos as datos
import escenarios_plantasim as escenarios
import exportar_turno as exportar
import piloto_integrado as piloto
from simulacion_estocastica.resultados import estimar
from simulador import motor

DESTINO = datos.ROOT / "build/plantasim/campanas"


def escribir(ruta, contenido):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(contenido, ensure_ascii=False, allow_nan=False, indent=2), encoding="utf-8"
    )
    tmp.replace(ruta)


def medir(r):
    a, b = r.instantaneas_cortes
    if r.en_curso or any(r.unidades_en_tope_fallos_por_recurso.values()):
        raise ValueError("Corrida sin vaciar o truncada por el límite de fallos")
    salidas = {}
    for f, n in b.terminadas_por_familia.items():
        salidas[f] = n - a.terminadas_por_familia[f]
        entradas = b.entradas_por_familia[f] - a.entradas_por_familia[f]
        if a.wip_por_familia[f] + entradas != salidas[f] + b.wip_por_familia[f]:
            raise ValueError(f"Inventario incoherente en {f}")
    return {
        **salidas,
        "bloqueo_min": (sum(b.bloqueo_s.values()) - sum(a.bloqueo_s.values())) / 60,
        "espera_mantenimiento_min": (b.espera_mantenimiento_s - a.espera_mantenimiento_s) / 60,
    }


def comparar(filas):
    return {k: asdict(estimar([par["B"][k] - par["A"][k] for par in filas])) for k in filas[0]["A"]}


def ejecutar(a, b, n, destino=DESTINO):
    escenarios.numero("réplicas", n, entero=True, minimo=2)
    casos = {"A": a, "B": b}
    plantas = {k: escenarios.preparar(v) for k, v in casos.items()}
    for k, planta in plantas.items():
        escenarios.politica_a996(planta[1], casos[k])
        exportar.programa(exportar.TURNO, planta, casos[k].get("intervalos_s"))
    manifiesto = {
        "schemaVersion": 1,
        "escenarios": casos,
        "replicas": n,
        "base": "A996_base",
        "revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=datos.ROOT, text=True
        ).strip(),
        "semilla": piloto.SEMILLA,
        "semilla_lab": piloto.SEMILLA + 77,
        "semilla_mantenimiento": piloto.SEMILLA + 91,
        "intervalo_s": [exportar.TURNO.inicio_s, exportar.TURNO.fin_s],
        "puestos_fijos": {k: p[3]["puestos_fijos"] for k, p in plantas.items()},
        "tecnicos": {
            k: p[3]["cobertura_mantenimiento"]["especialidades"] for k, p in plantas.items()
        },
    }
    identidad = hashlib.sha256(json.dumps(manifiesto, sort_keys=True).encode()).hexdigest()[:16]
    carpeta = destino / identidad
    carpeta.mkdir(parents=True, exist_ok=True)
    escribir(carpeta / "manifiesto.json", manifiesto)
    for k, v in casos.items():
        escribir(carpeta / f"{k}.json", v)
    filas = {}
    for i in range(n):
        ruta = carpeta / f"replica-{i}.json"
        if ruta.exists():
            par = json.loads(ruta.read_text(encoding="utf-8"))
            if par["replica"] != i or par["campana"] != identidad:
                raise ValueError("Registro de otra réplica")
            filas[i] = par
    faltan = [i for i in range(n) if i not in filas]
    for desde in range(0, len(faltan), 4):
        indices = faltan[desde : desde + 4]
        pares = {i: {"replica": i, "campana": identidad} for i in indices}
        # Las rutas y las llegadas son comunes dentro de cada lote, nunca entre alternativas.
        firmas = {}
        for k, planta in plantas.items():
            variantes = []
            for i in indices:
                rutas, parque, llegadas, kw = exportar.caso_motor(
                    None,
                    exportar.TURNO,
                    planta,
                    intervalos=casos[k].get("intervalos_s"),
                    a996=True,
                    cambios=casos[k],
                    replica=i,
                )
                firma = [
                    (campo, clave, gen.bit_generator.state)
                    for campo in ("rng_ciclos_por_clave", "rng_fallos_por_unidad")
                    for clave, gen in kw[campo].items()
                ]
                if firmas.setdefault(i, firma) != firma:
                    raise ValueError("No coinciden los flujos por recurso y unidad")
                variantes.append(kw)
            resultados = motor.simular_lote(rutas, parque, llegadas, variantes)
            for i, r in zip(indices, resultados, strict=True):
                pares[i][k] = medir(r)
        for i, par in pares.items():
            escribir(carpeta / f"replica-{i}.json", par)
            filas[i] = par
            print(f"Replicas {len(filas)}/{n}", flush=True)
    ordenadas = [filas[i] for i in range(n)]
    informe = carpeta / "informe.json"
    escribir(
        informe, {"manifiesto": manifiesto, "pares": ordenadas, "diferencias": comparar(ordenadas)}
    )
    return informe


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("a", type=Path)
    cli.add_argument("b", type=Path)
    cli.add_argument("--replicas", type=int, required=True)
    args = cli.parse_args()
    print(
        ejecutar(
            *(json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.a, args.b)),
            args.replicas,
        )
    )
