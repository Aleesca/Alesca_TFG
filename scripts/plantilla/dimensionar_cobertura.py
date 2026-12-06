"""Publica una cobertura conservadora ejecutable, separada de carga humana.

H-RES-01 reserva una persona por ciclo completo y preparación. No introduce
tiempos humanos ni libera una plantilla industrial o una nómina.
"""

from __future__ import annotations

import argparse
import math
from collections import defaultdict
from pathlib import Path

import almacen_datos as datos
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.motor import MotorEstocastico
from simulacion_estocastica.personal import (
    Fase,
    Operacion,
    Persona,
    Trabajo,
    simular_personal,
)
from simulacion_estocastica.personal_planta import (
    MotorPersonal,
    fases_reserva,
    pico_reserva,
)

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/cobertura-plantilla.json"


def comprobar_traza(traza):
    """Verifica que la asignación no solapa personas dentro de su habilitación."""
    libres = {}
    for fila in sorted(traza, key=lambda f: (f["inicio_s"], f["fin_s"])):
        clave = fila.get("grupo", fila["recurso"]), fila["persona"]
        if fila["inicio_s"] < libres.get(clave, 0) - 1e-8:
            raise AssertionError("persona simultanea en dos fases")
        libres[clave] = fila["fin_s"]


def mantenimiento(caso, llegadas):
    """Dimensiona solo las averías explícitas existentes y un estrés de dos.

    No deduce fiabilidad del 0,85 ni adopta tasas o tiempos medios nuevos.
    Cero espera es el criterio de cobertura elegido para estos eventos.
    """
    fallo = fallo_centro_culata(caso)
    escenarios = {
        "S3_existente": (fallo,),
        "H-MANT-01_dos_simultaneas": (
            fallo,
            FalloExplicito(fallo.recurso, 1, fallo.inicio_s, fallo.reparacion_s),
        ),
    }
    resultados = []
    for nombre, fallos in escenarios.items():
        casos = []
        for n in range(1, len(fallos) + 1):
            motor = MotorEstocastico(
                caso["rutas"],
                caso["parque"],
                None,
                Politica(mantenedores=n, fallos=fallos),
            )
            resultado = motor.correr(llegadas, comprobar=True)
            esperadas = {l.familia: l.piezas for l in llegadas}
            if resultado.base.terminadas != esperadas or resultado.base.en_curso:
                raise AssertionError("conservacion en ensayo de mantenimiento")
            casos.append(
                {
                    "mantenedores": n,
                    "fallos": resultado.fallos,
                    "reparacion_activa_s": resultado.reparacion_s,
                    "espera_mantenimiento_s": resultado.espera_mantenimiento_s,
                    "fin_vaciado_s": resultado.base.makespan_s,
                }
            )
        aptos = [f for f in casos if abs(f["espera_mantenimiento_s"]) < 1e-8]
        resultados.append(
            {
                "escenario": nombre,
                "casos": casos,
                "minimo_cero_espera_en_escenario": min(
                    f["mantenedores"] for f in aptos
                ),
            }
        )
    return {
        "criterio": "cero espera de mantenedor en los fallos explicitos ensayados",
        "alcance": "Un especialista polivalente por reparacion, presencia continua; no incluye prevencion ni fallos adicionales. No combinada con limitacion de produccion.",
        "escenarios": resultados,
        "dotacion_industrial": None,
    }


def transporte_parametrico(caso, referencia):
    """Demanda congelada por enlace; sensibilidad, sin adoptar layout o flota.

    Cuatro piezas por misión es un parámetro de ensayo, no una capacidad física
    acreditada. El servicio retiene simultáneamente medio y conductor, e incluye
    manipulación y retorno. No se suma a las manipulaciones de operación.
    """
    enlaces = defaultdict(list)
    for (familia, _pieza), intervalos in referencia.intervalos.items():
        fin_op = {op: fin for op, _inicio, fin, _unidad in intervalos}
        for i, paso in enumerate(caso["rutas"][familia][:-1]):
            enlaces[f"{familia}:{i}"].append(fin_op[paso.suboperaciones[-1].id])
    solicitudes = []
    for enlace, instantes in sorted(enlaces.items()):
        for i in range(0, len(instantes), 4):
            grupo = sorted(instantes)[i : i + 4]
            solicitudes.append((f"{enlace}:{i}", max(grupo)))
    casos = []
    for servicio_s in (30, 60, 120):
        eventos = sorted(
            e for _id, t in solicitudes for e in ((t, 1), (t + servicio_s, -1))
        )
        actual = pico = 0
        for _t, cambio in eventos:
            actual += cambio
            pico = max(pico, actual)
        trabajos = [Trabajo(id_, ("viaje",), t) for id_, t in solicitudes]
        op = Operacion(
            "viaje",
            "medio",
            servicio_s,
            (
                Fase(
                    "servicio_completo",
                    servicio_s,
                    "conducir",
                    "H-TRANS-01: sensibilidad de servicio, no tiempo de recorrido",
                ),
            ),
        )
        personas = [Persona(f"P{i}", frozenset({"conducir"})) for i in range(pico)]
        resultado = simular_personal(trabajos, {"viaje": op}, {"medio": pico}, personas)
        if (
            resultado["cola_maquina_s"] > 1e-6
            or resultado["espera_manual_maquina_s"] > 1e-6
        ):
            raise AssertionError("pico no cubre misiones congeladas")
        casos.append(
            {
                "servicio_total_s_mision": servicio_s,
                "misiones": len(solicitudes),
                "pico_medios_y_conductores_sin_espera": pico,
                "reserva_conductor_h": len(solicitudes) * servicio_s / 3600,
            }
        )
    return {
        "estado": "sensibilidad_parametrica_sin_flota_adoptada",
        "piezas_por_mision_hipoteticas": 4,
        "enlaces": len(enlaces),
        "casos": casos,
        "regla": "Una mision por cada cuatro salidas de un enlace, solicitud al salir la cuarta; conductor y medio exclusivos hasta retorno. Pico exacto para cero espera de esta demanda congelada.",
        "limite": "No valida carga fisica, recorridos, carga/descarga adicional ni recepcion/expedicion. Las entregas no retroalimentan la produccion: no constituye ensayo logistico acoplado ni dimensionado de flota industrial.",
        "dotacion_adoptada": None,
    }


def calcular_cobertura(piezas=540):
    """Contrasta la cobertura conservadora con 540 entradas por familia."""
    if isinstance(piezas, bool) or not isinstance(piezas, int) or piezas != 540:
        raise ValueError("ventana publicable fija de 540 por familia")
    caso = det.construir_referencia()
    llegadas = [det.Llegadas(f, piezas, caso["intervalo_s"]) for f in det.FAMILIAS]
    referencia = det.Motor(caso["rutas"], caso["parque"]).correr(llegadas)
    fases = fases_reserva(caso["rutas"])
    motor = MotorPersonal(caso["rutas"], caso["parque"], caso["parque"], fases)
    resultado = motor.correr(llegadas)
    comprobar_traza(motor.traza_personal)
    picos = pico_reserva(motor.traza_personal, caso["parque"])
    if not math.isclose(
        resultado.makespan_s, referencia.makespan_s, rel_tol=0, abs_tol=1e-8
    ):
        raise AssertionError("cobertura altera referencia")
    if resultado.terminadas != referencia.terminadas or resultado.en_curso:
        raise AssertionError("conservacion de piezas")
    if any(motor.espera_personal_s.values()):
        raise AssertionError("cobertura insuficiente")
    if any(picos[r] > caso["parque"][r] for r in caso["parque"]):
        raise AssertionError("revisar dotacion: concurrencia supera el parque instalado")
    for r in caso["parque"]:
        if not math.isclose(
            resultado.proceso_s[r], referencia.proceso_s[r], abs_tol=1e-5
        ) or not math.isclose(
            resultado.preparacion_s[r], referencia.preparacion_s[r], abs_tol=1e-5
        ):
            raise AssertionError("cambia contabilidad de ciclo o preparacion")
    resultado_cobertura = {
        "estado": "cobertura_conservadora_ejecutable_no_plantilla_industrial",
        "hipotesis": {
            "H-RES-01": "Reservar una persona habilitada durante todo ciclo, incluido automatico, y toda preparacion. Pools por recurso, sin polivalencia entre puestos. Atencion reservada no es trabajo humano activo.",
            "cobertura": "Continuidad de puestos en tiempo abierto neto; exige relevo externo al modelo. No hay desplazamientos, descansos adicionales ni calendario individual.",
            "tareas": "Una persona basta para cada fase modelada. No se comprueban manipulaciones a dos personas, OP-95, laboratorio adicional, prevencion ni logistica.",
        },
        "programa": {
            "piezas_por_familia": piezas,
            "intervalo_s": caso["intervalo_s"],
            "apertura_h_anuales_referencia": datos.load(
                ROOT / det.TAP, pointer="/horas_nominales_base"
            ),
            "limite": "Ventana de arranque y vaciado; no certifica produccion anual de 300000 buenas.",
        },
        "plantilla_entrada": {
            "lista_para_motor_determinista_personal": True,
            "lista_para_motor_estocastico_con_personal": True,
            "personas_simultaneas_reservadas": sum(picos.values()),
            "puestos_parque_instalado": sum(caso["parque"].values()),
            "holgura_disponibilidad_r0": {
                r: caso["parque"][r] - picos[r]
                for r in caso["parque"]
                if caso["parque"][r] > picos[r]
            },
            "nota_concurrencia_r0": (
                "Bajo el reloj nominal sin averias (66,908 s/entrada), la concurrencia "
                "determinista en centro_culata alcanza 41 puestos frente a 45 instalados "
                "(los 4 adicionales constituyen la reserva VDI 3423 / recuperacion estocastica)."
            ),
            "recursos": [
                {
                    "id": r,
                    "personas": n,
                    "habilitacion": r,
                    "calendario": "cobertura_continua_en_tiempo_abierto_neto",
                    "reserva_h_ventana": motor.reserva_personal_s[r] / 3600,
                    "espera_personal_s": motor.espera_personal_s[r],
                }
                for r, n in picos.items()
            ],
        },
        "contraste": {
            "terminadas": resultado.terminadas,
            "en_curso": resultado.en_curso,
            "fin_referencia_s": referencia.makespan_s,
            "fin_con_personal_s": resultado.makespan_s,
            "espera_personal_s": sum(motor.espera_personal_s.values()),
            "regla_minimo": "Pico de intervalos reservados por recurso. Es minimo para reproducir estos intervalos sin espera bajo H-RES-01; no minimo de trabajo manual ni economico.",
            "persona_unica_y_ciclos_conciliados": True,
        },
        "mantenimiento": mantenimiento(caso, llegadas),
        "nomina": {
            "personas": None,
            "motivo": "Escenario de cobertura, sin jornada ni cuadrante adoptados; no sumar reservas y mantenimiento de ensayos separados.",
        },
        "fuentes_sha256": {
            p: datos.digest(ROOT / p)
            for p in (
                det.CUL,
                det.TAP,
                det.CIG,
                det.RECUENTO,
                "scripts/simulacion/simulacion_determinista/simulacion_determinista.py",
                "scripts/simulacion/simulacion_estocastica/personal.py",
                "scripts/simulacion/simulacion_estocastica/personal_planta.py",
                "scripts/simulacion/simulacion_estocastica/campana.py",
                "scripts/simulacion/simulacion_estocastica/motor.py",
                "scripts/plantilla/dimensionar_cobertura.py",
            )
        },
    }
    resultado_cobertura["transporte"] = transporte_parametrico(caso, referencia)
    return resultado_cobertura


def main():
    """Publica la cobertura simultánea H-RES-01 y resume el contraste de flujo."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--piezas", type=int, choices=(540,), default=540)
    args = parser.parse_args()
    resultado = calcular_cobertura(args.piezas)
    datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    print(
        f"Cobertura H-RES-01: {resultado['plantilla_entrada']['personas_simultaneas_reservadas']} puestos simultaneos; escenario, no nomina"
    )
    print(
        f"Vaciado {resultado['contraste']['fin_con_personal_s']:.6f} s; espera de atencion cero"
    )


if __name__ == "__main__":
    main()
