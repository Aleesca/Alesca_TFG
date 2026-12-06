"""Compara uno y dos tornos de OP-20 con el mismo parque y traslado nulo.

Ejecutar con scripts/uv.sh run --locked python scripts/simulacion/contrastar_tornos_op20.py.
"""

from __future__ import annotations

import math

import almacen_datos as datos
import contrastar_continuidad_fabricacion as continuidad
import simulacion_determinista.simulacion_determinista as det
from contrastar_disponibilidad_estocastica import TAKT_NOMINAL_ENTRADAS_S
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, Politica

ROOT = continuidad.ROOT
DESTINO = "data/fabricacion/resultados/contraste-tornos-op20.json"
CORTE_RADIAL_MM = 2.1
AVANCE_MM = 0.25
VELOCIDAD_M_MIN = 180.0
ANCHO_PISTA_MM = 20.0
DIAMETROS_MM = (69.0, 64.8)


def tiempo_corte_s(diametro_mm: float) -> float:
    """Tres pistas de 20 mm a velocidad de corte constante, en un solo paso."""
    if not math.isclose(CORTE_RADIAL_MM, (69.0 - 64.8) / 2):
        raise ValueError("El paso único deja de coincidir con el desbaste Ø69 a Ø64,8")
    revoluciones = 1000.0 * VELOCIDAD_M_MIN / (math.pi * diametro_mm)
    return 3.0 * ANCHO_PISTA_MM / (AVANCE_MM * revoluciones) * 60.0


def calcular():
    """Repite el fallo de una unidad y publica el déficit de uno y de dos tornos."""
    caso = det.construir_referencia()
    rutas, parque, grupos, dotacion, fases = continuidad._configuracion(caso)
    if parque["torno_pistas_OP20"] != 1 or parque["lavadora_culata"] != 5:
        raise ValueError("El parque de partida ya no es un torno y cinco lavadoras")
    if parque["centro_tapa"] != 8:
        raise ValueError("TAP-01 de esta sensibilidad ya no es E0")
    intervalo = TAKT_NOMINAL_ENTRADAS_S
    piezas = det.ENTRADAS_CONTRASTE
    cortes = list(range(continuidad.INICIO_MEDIDA, piezas + 1, continuidad.BLOQUE))
    llegadas = [det.Llegadas(familia, piezas, intervalo) for familia in det.FAMILIAS]
    duracion = fallo_centro_culata(caso).reparacion_s
    origen = continuidad.INICIO_FALLO * intervalo

    def correr(tornos, fallo):
        parque_local = dict(parque)
        parque_local["torno_pistas_OP20"] = tornos
        resultado = continuidad.MotorConRecorridos(
            rutas,
            parque_local,
            None,
            Politica(fallos=(fallo,) if fallo else ()),
            traslados={},
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupos,
            registrar_traza=False,
        ).correr(llegadas)
        base = resultado.base
        if base.en_curso or base.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError("La corrida no cierra el balance de piezas")
        return continuidad.fines_de(base.intervalos, "CIG")

    fallo = FalloExplicito("torno_pistas_OP20", 0, origen, duracion)
    comparacion = {}
    for tornos in (1, 2):
        nominal = correr(tornos, None)
        con_fallo = correr(tornos, fallo)
        comparacion[str(tornos)] = continuidad._recuperacion(
            nominal,
            con_fallo,
            intervalo=intervalo,
            cortes=cortes,
            inicio_fallo=origen,
            fin_reparacion=origen + duracion,
        )
    fuentes = (
        det.CUL,
        det.TAP,
        det.CIG,
        det.RECUENTO,
        continuidad.ENCAJE,
        continuidad.CATALOGO,
        continuidad.CONTRASTE_PERSONAL,
        "scripts/simulacion/contrastar_tornos_op20.py",
        "scripts/simulacion/contrastar_continuidad_fabricacion.py",
        "scripts/simulacion/contrastar_disponibilidad_estocastica.py",
    )
    return {
        "estado": "sensibilidad_de_un_torno_y_dos_en_op20_reloj_nominal",
        "alcance": (
            "Reloj nominal de entradas (66,9081 s/entrada, sin descuento 0,85 de "
            "disponibilidad en máquina). Mismo parque de partida, traslado nulo y perfil "
            "de atención del contraste de continuidad; cambia solo el número de tornos "
            "de OP-20. TAP-01 permanece en E0. No incluye recorridos ni flota."
        ),
        "condiciones": {
            "tornos": [1, 2],
            "lavadoras_culata": parque["lavadora_culata"],
            "centros_tapa": parque["centro_tapa"],
            "piezas_por_familia": piezas,
            "intervalo_s": intervalo,
            "takt_nominal_sin_descuento_085": True,
            "fallo_inicio_entrada": continuidad.INICIO_FALLO,
            "fallo_duracion_s": duracion,
            "cortes_entradas": continuidad.BLOQUE,
        },
        "corte_tres_pistas_s": {
            str(diametro): round(tiempo_corte_s(diametro), 2) for diametro in DIAMETROS_MM
        },
        "recuperacion": comparacion,
        "fuentes_sha256": {ruta: datos.digest(ROOT / ruta) for ruta in fuentes},
    }


def main():
    """Publica la sensibilidad de uno y dos tornos."""
    resultado = calcular()
    datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    for tornos, rec in resultado["recuperacion"].items():
        print(
            tornos,
            rec["deficit_maximo_piezas"],
            rec["saldo_piezas_pendientes_al_cierre"],
            rec["retorno_ritmo_desde_reparacion_s"],
            rec["absorcion_desde_reparacion_s"],
        )


if __name__ == "__main__":
    main()
