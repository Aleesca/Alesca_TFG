"""Suma reservas conceptuales por función sin convertirlas en aptitud acreditada."""

import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def buscar_fila_almacen(almacenamiento, entregas, bloque, niveles, pasillo):
    """Localiza una disposición exacta, sin adoptar una menor para una parcela."""
    for fila in almacenamiento["resultados"]:
        if (
            fila["entregas"] == entregas
            and fila["bloque"] == bloque
            and fila["niveles_incluido_suelo"] == niveles
            and math.isclose(fila["pasillo_m"], pasillo, abs_tol=1e-6)
        ):
            return fila
    raise ValueError("No se encontró el bloque común de almacén")


def intervalo(elementos):
    """Valida cada reserva funcional y suma ambos escenarios de estudio."""
    if not elementos:
        raise ValueError("Se requiere un desglose funcional")
    for b in elementos:
        lo, hi = b["superficie_minima_m2"], b["superficie_estandar_m2"]
        if (
            any(
                isinstance(v, bool)
                or not isinstance(v, (int, float))
                or not math.isfinite(v)
                for v in (lo, hi)
            )
            or not 0 < lo <= hi
        ):
            raise ValueError("Reserva funcional inválida")
    return [
        round(sum(b[k] for b in elementos), 2)
        for k in ("superficie_minima_m2", "superficie_estandar_m2")
    ]


def evaluar_escenario_almacen(
    almacen_fila, suma_min_a, suma_est_a, techos_parcelas, req_exterior
):
    """Contrasta condiciones escalares necesarias, sin deducir encaje geométrico."""
    sup = almacen_fila["superficie_m2"]
    nave = [round(sup + a, 2) for a in (suma_min_a, suma_est_a)]
    exterior = intervalo(req_exterior["zonas_exteriores"])
    suma = [round(n + e, 2) for n, e in zip(nave, exterior, strict=True)]
    contraste = []
    for p in techos_parcelas:
        limites = [
            p.get(k)
            for k in ("techo_ocupacion_planta_baja_m2", "techo_edificable_total_m2")
        ]
        techo = min(limites) if all(v is not None for v in limites) else None
        margen = [round(techo - a, 2) for a in nave] if techo is not None else None
        contraste.append(
            {
                "espacio_id": p["espacio_id"],
                "nombre": p["nombre"],
                "superficie_parcela_m2": p["superficie_parcela_m2"],
                "base_superficie": p.get(
                    "base_superficie", "ver registro de identidades"
                ),
                "techo_efectivo_planta_baja_m2": techo,
                "margen_techo_frente_nave_m2": margen,
                "supera_comprobacion_escalar_escenario_compacto": None
                if techo is None
                else techo >= nave[0] and p["superficie_parcela_m2"] >= suma[0],
                "supera_comprobacion_escalar_escenario_holgado": None
                if techo is None
                else techo >= nave[1] and p["superficie_parcela_m2"] >= suma[1],
                "base_techo": p["base_techo"],
                "admisibilidad": "inconcluso",
                "limite": "Una suma de áreas y techos no verifica la forma, retranqueos, ocupación simultánea de exteriores, maniobras ni utilidad de una ampliación.",
            }
        )
    return {
        "entregas": almacen_fila["entregas"],
        "bloque_almacen": almacen_fila["bloque"],
        "niveles_incluido_suelo": almacen_fila["niveles_incluido_suelo"],
        "pasillo_m": almacen_fila["pasillo_m"],
        "bastidores_por_familia": almacen_fila["bastidores_por_familia"],
        "superficie_almacen_m2": sup,
        "lados_almacen_m": almacen_fila["lados_m"],
        "superficie_A_intervalo_m2": [suma_min_a, suma_est_a],
        "superficie_planta_total_intervalo_m2": nave,
        "superficie_exterior_camiones_intervalo_m2": exterior,
        "suma_aritmetica_cubierto_y_exterior_m2": suma,
        "contraste_parcelas": contraste,
    }


def calcular(config, almacenamiento):
    """Aplica el mismo programa conceptual a todas las candidaturas inventariadas."""
    a = intervalo(config["bloques_funcionales_A"])
    exterior = config["requerimiento_exterior_maniobra_camiones"]
    e = intervalo(exterior["zonas_exteriores"])
    if e != [
        exterior["superficie_exterior_minima_m2"],
        exterior["superficie_exterior_estandar_con_duotrailer_m2"],
    ]:
        raise ValueError("Los subtotales exteriores no coinciden con su desglose")
    ref = config["bloque_almacen_referencia"]
    fila = buscar_fila_almacen(
        almacenamiento,
        ref["entregas"],
        ref["bloque"],
        ref["niveles_incluido_suelo"],
        ref["pasillo_m"],
    )
    if not math.isclose(fila["superficie_m2"], ref["superficie_m2"], abs_tol=0.01):
        raise ValueError("La superficie de almacén no coincide con el cálculo vigente")
    techos = config["techos_parcelas_para_contraste"]
    if len({p["espacio_id"] for p in techos}) != len(techos):
        raise ValueError("Candidatura duplicada en el contraste")
    sens = buscar_fila_almacen(
        almacenamiento,
        "ENTREGAS_INTERRUMPIDAS",
        ref["bloque"],
        ref["niveles_incluido_suelo"],
        ref["pasillo_m"],
    )
    return {
        "fase": config["fase"],
        "estado": config["estado"],
        "fecha_consulta": config["fecha_consulta"],
        "alcance": config["alcance"],
        "programa_comun": config["programa_comun"],
        "fundamento_metodologico": config["fundamento_metodologico"],
        "requerimiento_exterior_maniobra_camiones": exterior,
        "resumen_bloques_A": {
            "num_bloques": len(config["bloques_funcionales_A"]),
            "intervalo_A_m2": a,
            "desglose_bloques": config["bloques_funcionales_A"],
        },
        "resumen_espacio_exterior_camiones": {
            "num_zonas_exteriores": len(exterior["zonas_exteriores"]),
            "intervalo_E_camiones_m2": e,
            "desglose_zonas_exteriores": exterior["zonas_exteriores"],
        },
        "escenario_referencia_entregas_continuadas": evaluar_escenario_almacen(
            fila, *a, techos, exterior
        ),
        "sensibilidad_entregas_interrumpidas": evaluar_escenario_almacen(
            sens, *a, techos, exterior
        ),
        "sintesis_cribado": {
            "emplazamiento_elegido": None,
            "alcance": "Este contraste escalar no elige ubicación. La elección académica está en seleccion.json y balance-criterios.json.",
            "minimo_industrial_acreditado_m2": None,
            "conclusion_operativa": "Reservas conceptuales comunes; sin rango óptimo de parcela ni límite superior. Contrastar programa, forma, envolvente, exteriores y accesos. La comparación académica conserva las condiciones pendientes; los valores compactos/holgados no son mínimos industriales acreditados.",
        },
    }


def main():
    """Guarda escenarios y huellas de los datos realmente consumidos."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.entrada.read_text(encoding="utf-8"))
    almacen_path = ROOT / config["entradas_vinculadas"]["almacenamiento_preliminar"]
    resultado = calcular(config, json.loads(almacen_path.read_text(encoding="utf-8")))
    paths = [args.entrada, almacen_path]
    resultado["trazabilidad"] = {
        "sha256_entradas": {
            p.resolve().relative_to(ROOT).as_posix(): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in paths
        },
        "sha256_codigo": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "Escenarios conceptuales recalculados; contraste escalar sin elección automática."
    )


if __name__ == "__main__":
    main()
