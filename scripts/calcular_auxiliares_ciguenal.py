"""Inventario y presupuesto hipotético de eventos CIG-02M.

La secuencia presupuestada alterna +/− en cada una de las nueve capas.
R1 hasta Rc=33 ya está en el corte; R2, R3 e indexado son auxiliares.
Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_auxiliares_ciguenal.py.
"""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]


def presupuesto():
    """Tiempos académicos en serie, no prestaciones de una máquina elegida."""
    radial = 144 * 67 / 3000 * 60
    axial = (684 + 228) / 3000 * 60
    return {
        "aproximacion": round(radial + axial + 72 * 2, 3),
        "cambios": 72 * (2 + 3 + 1 + 1) + 72 * 4,
        "manipulacion": 3 * 60 + 2 * 90 + 60,
        "control": 4 * 90,
    }


def inventario():
    secuencia = []
    for mun, fase, anillos in [
        (1, 0, [1, 2]),
        (4, 0, [4, 5]),
        (2, 180, [2, 3]),
        (3, 180, [3, 4]),
    ]:
        for capa in range(1, 10):
            for signo in [1, -1]:
                anterior = secuencia[-1] if secuencia else None
                secuencia.append(
                    {
                        "munequilla": mun,
                        "fase_grados": fase,
                        "anillos_activos": anillos,
                        "capa": capa,
                        "signo": signo,
                        "relevo_previo": anterior is not None
                        and anterior["signo"] != signo,
                        "transferencia_anillos_previa": anterior is not None
                        and anterior["munequilla"] != mun,
                        "inversion_fase_previa": anterior is not None
                        and anterior["fase_grados"] != fase,
                    }
                )
    n = len(secuencia)
    return {
        "estado": "Secuencia y presupuesto académico; duraciones hipotéticas sin solapes",
        "orden": "M1 → M4 → M2 → M3; capas 1…9, signo + y después −",
        "semipasadas": secuencia,
        "eventos": {
            "arranques_240_rpm": n,
            "paradas_orientadas_theta_0": n,
            "enclavamientos_C": n,
            "liberaciones_C": n,
            "retornos_R2_a_centro_local_en_Rc33": n,
            "salidas_R3_de_Rc33_a_Rc100": n,
            "entradas_R3_de_Rc100_a_Rc33": n,
            "relevos_MR1_180_grados": sum(s["relevo_previo"] for s in secuencia),
            "relevos_MR1_retorno_estado_inicial": 1,
            "transferencias_pareja_anillos": sum(
                s["transferencia_anillos_previa"] for s in secuencia
            ),
            "inversiones_fase_platos": sum(
                s["inversion_fase_previa"] for s in secuencia
            ),
            "controles_por_munequilla": 4,
            "cambios_a_plaquita_08_PM_consumidos": 0,
        },
        "cadena_por_semipasada": [
            "Con extremos capturados y pareja activa confirmada: herramienta en corredor local Rc100.",
            "Tras el relevo necesario: confirmar bloqueo M-R1; entrar R3 hasta Rc33 y posicionar R2 con C enclavado en theta0.",
            "Liberar C, arrancar a 240 rpm; ejecutar entrada, semipasada y retirada R1 hasta Rc33, ya contadas en el corte.",
            "Parar, orientar theta0 y enclavar C; retornar R2 al centro local y salir R3 hasta Rc100.",
            "Si hay otra semipasada: desbloquear M-R1, indexar 180 grados y bloquear; comprobar posición antes de entrar.",
        ],
        "transferencias": [
            "M1→M4: cerrar soporte sustituto antes de liberar el anterior; pasar de anillos 1–2 a 4–5.",
            "M4→M2: transferir a 2–3; sostener antes de desbloquear correderas; cambiar +44→−44 mm, bloquear, ajustar contrapesos y comprobar ejes/fase.",
            "M2→M3: cerrar anillo 4 antes de abrir 2; quedan 3–4. Mantener ambos extremos capturados.",
        ],
        "cierre_ciclo_repetitivo": {
            "estado_final": "M3; fase 180 grados; anillos 3–4; signo M-R1 −",
            "estado_inicial_siguiente": "M1; fase 0 grados; anillos 1–2; signo M-R1 +",
            "actuaciones": "Restablecer el signo M-R1, la fase, la disposición de anillos y la posición axial; presupuestar en serie con descarga y carga.",
            "distancia_axial_centros_interna_mm": 342 + 228 + 114,
            "distancia_axial_cierre_mm": 228,
            "limite": "Distancias entre centros nominales como recorrido académico; no son trayectoria ejecutada. El relevo de retorno se incluye una vez en cambios.",
        },
        "condiciones": [
            "En cada transferencia mantener al menos tres apoyos cerrados según la secuencia de estudio, sin añadir contrapunto.",
            "Palpar fase, excentricidad y diámetro por muñequilla; repetir referencia tras cada transferencia y antes de retirar referencias en CIG-02E.",
            "Cargas, umbrales y funciones de seguridad del enclavamiento requieren definición por el fabricante e integración; no se certifican.",
        ],
        "duraciones_s": presupuesto(),
        "sin_doble_consumo": {
            "R1": "Dentro del subtotal de corte; no sumar como auxiliar.",
            "R2_R3": "Dentro de aproximación estimada; no añadir el inventario otra vez.",
            "indexado": "Dentro de cambios estimados, incluidos arranque, parada y enclavamientos.",
            "anillos_fase": "Dentro de manipulación, incluidos el retorno de fase y carga/descarga supuestos.",
            "metrologia": "Dentro de control.",
            "08_PM": "Cambio y acabado excluidos.",
            "cierre_ciclo": "Incluido una vez en aproximación, cambios y manipulación, sin solape supuesto.",
        },
        "distancia_radial_R3_total_mm": 2 * n * (100 - 33),
        "velocidad_radial_media_minima_si_solo_R3_en_240s_mm_min": 2
        * n
        * 67
        / 240
        * 60,
        "limite": "3000 mm/min de velocidad media de estudio y las duraciones de maniobra son hipótesis para presupuestar, no prestaciones medidas. El retorno se cuenta sin solaparlo con carga. No se acredita el recorrido real ni un ciclo industrial.",
        "normativa": {
            "referencia": "UNE-EN ISO 23125:2015, versión corregida 2016-03-15",
            "acceso": "https://catoute.unileon.es/view/action/uresolver.do?operation=resolveService&package_service_id=13081111650005772&institutionId=5772&customerId=5770&VE=true",
            "lector": "https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/pdf/UNE/N0055172",
            "consulta": "2026-11-11; texto español leído en AENORmas: 5.2.3, 5.8, 6.2.2, 6.2.3 y 6.2.5",
            "aplicacion": "Actuación manual del portapieza con husillos parados; conservar y monitorizar apriete y recorrido; prevenir movimientos imprevistos y validar velocidades al reiniciar. La norma no aporta segundos ni cualifica el montaje propuesto.",
        },
    }


def main():
    result = inventario()
    path = "data/fabricacion/comprobacion-montaje-excentrico.json"
    montaje = datos.load(path)
    montaje["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"][
        "inventario_auxiliares"
    ] = result
    datos.save(path, montaje, ensure_ascii=False, indent=2)
    print(result["eventos"])


if __name__ == "__main__":
    main()
