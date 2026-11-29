"""Calcula la demanda operativa de aparcamiento de U-45 comercial, plazas PMR
(CTE DB-SUA 9), itinerarios peatonales protegidos y recuento geométrico en plano.

Publica `data/distribucion-planta/resultados/aparcamiento-operativo-u45.json` en SQLite.
"""

from __future__ import annotations

import math

import almacen_datos as datos

DESTINO = "data/distribucion-planta/resultados/aparcamiento-operativo-u45.json"
COBERTURA_TURNO = "data/fabricacion/resultados/cobertura-turno-u45.json"
VALIDACION_SUP08 = "data/distribucion-planta/resultados/validacion-sup08.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"

ALPHA_OPERATIVO = 0.85  # Polígono industrial periurbano España (DGT/IDAE): ~90 % coche, ocup. ~1,06
ALPHA_CONSERVADOR = 1.00
VISITAS_SERVICIOS = 20
PLAZAS_POR_PMR_PROYECTO = 33  # Criterio conservador de diseño, DB-SUA 9 §1.2.3.2.b

# Geometría estándar y PMR (m)
ANCHO_PLAZA_M = 2.50
LARGO_PLAZA_M = 5.00
ANCHO_PMR_M = 2.20
ZONA_TRANSFERENCIA_PMR_M = 1.50  # Ancho de proyecto, compartido por plazas contiguas


def _calcular_escenario(nombre: str, n_turno: int, diurnos: int, alpha: float) -> dict:
    """Calcula plazas requeridas para un escenario de plantilla y reparto modal."""
    relevo_personal = 2 * n_turno + diurnos
    plazas_personal = math.ceil(relevo_personal * alpha)
    plazas_total = plazas_personal + VISITAS_SERVICIOS
    pmr_min = math.ceil(plazas_total / PLAZAS_POR_PMR_PROYECTO)
    return {
        "escenario": nombre,
        "plantilla_taller_por_turno": n_turno,
        "diurnos_oficina": diurnos,
        "personas_relevo_completo": relevo_personal,
        "reparto_modal_alpha": alpha,
        "plazas_personal": plazas_personal,
        "plazas_visitas_servicios": VISITAS_SERVICIOS,
        "plazas_totales_requeridas": plazas_total,
        "plazas_pmr_segun_criterio_proyecto": pmr_min,
    }


def calcular() -> dict:
    """Calcula demanda operativa y comprueba trazado geométrico en banda Sur U-45."""
    cobertura = datos.load(COBERTURA_TURNO)
    val_sup08 = datos.load(VALIDACION_SUP08)
    encaje_u45 = datos.load(ENCAJE_COMERCIAL, pointer="/layouts/U-45")

    n_op = int(val_sup08["contraste_plantilla_turno"]["operativo_u45_por_turno"])  # 101
    n_env = int(val_sup08["contraste_plantilla_turno"]["envolvente_sup08_por_turno"])  # 108
    diurnos = int(val_sup08["contraste_plantilla_turno"]["diurnos_oficina"])  # 42
    n_hres01 = 116 + int(
        cobertura["resumen_plantilla_turno"]["perfil_operativo_recomendado"]["indirectos_por_turno"]
    )  # 139

    largo_nave_m = float(encaje_u45["layout"]["largo_m"])  # 193,0 m
    caja_base = encaje_u45["contraste_parcela"]["rectangulo_cribado_base"]
    caja_sens = encaje_u45["contraste_parcela"]["rectangulo_cribado_sensibilidad_35m_334pl"]

    esc_operativo = _calcular_escenario("operativo_u45_alpha_085", n_op, diurnos, ALPHA_OPERATIVO)
    esc_op_100 = _calcular_escenario("operativo_u45_alpha_100", n_op, diurnos, ALPHA_CONSERVADOR)
    esc_env_085 = _calcular_escenario("envolvente_sup08_alpha_085", n_env, diurnos, ALPHA_OPERATIVO)
    esc_env_100 = _calcular_escenario("cribado_envolvente_alpha_100", n_env, diurnos, ALPHA_CONSERVADOR)
    esc_hres_085 = _calcular_escenario("sensibilidad_H_RES_01_alpha_085", n_hres01, diurnos, ALPHA_OPERATIVO)

    # Comprobación geométrica sobre la banda Sur existente de U-45 (193,0 x 44,0 m = 8.492 m²)
    fondo_banda_m = float(caja_base["fondo_aparcamiento_sur_m"])
    superficie_banda_m2 = round(largo_nave_m * fondo_banda_m, 2)  # 8.492,0 m²
    longitud_util_fila_m = largo_nave_m - 12.0  # 181,0 m (descontando cabeceras de giro/acceso)

    # Desglose de fondo (m): 4 filas x 5,0 + 2 calles x 6,5 + 2 pasillos peatonales x 2,0 + acera SUP-08 2,5 + cabeceras/drenaje 4,5 = 44,0 m
    fondo_desglose = {
        "cuatro_filas_bateria_5m": 20.0,
        "dos_calles_bidireccionales_6_5m": 13.0,
        "dos_andenes_peatonales_protegidos_2m": 4.0,
        "acera_perimetral_enlace_sup08": 2.5,
        "margen_cabeceras_y_drenaje": 4.5,
        "total_fondo_m": 44.0,
    }

    # Filas 2, 3 y 4: descontando 2 pasos peatonales transversales protegidos de 2,5 m cada uno (5,0 m) -> 176,0 m -> 70 plazas -> 68 con holgura
    largo_util_con_pasos_m = longitud_util_fila_m - 2 * 2.5  # 176,0 m
    estandar_por_fila_234 = int(largo_util_con_pasos_m // ANCHO_PLAZA_M) - 2  # 68 plazas/fila (holgura 6,0 m)
    estandar_ultimas_tres_filas = 3 * estandar_por_fila_234

    # Dimensionar la reserva PMR sobre la capacidad de la banda, usando como cota
    # superior el recuento con plazas estándar en toda la primera fila.
    capacidad_maxima = int(longitud_util_fila_m // ANCHO_PLAZA_M) + estandar_ultimas_tres_filas
    pmr_trazadas = math.ceil(capacidad_maxima / PLAZAS_POR_PMR_PROYECTO)
    zonas_transferencia = math.ceil(pmr_trazadas / 2)
    largo_pmr_m = pmr_trazadas * ANCHO_PMR_M + zonas_transferencia * ZONA_TRANSFERENCIA_PMR_M
    estandar_fila1 = int((longitud_util_fila_m - largo_pmr_m) // ANCHO_PLAZA_M)
    estandar_trazadas = estandar_fila1 + estandar_ultimas_tres_filas
    total_trazadas = pmr_trazadas + estandar_trazadas

    cambia_caja_exterior = esc_operativo["plazas_totales_requeridas"] > total_trazadas

    return {
        "estado": "aparcamiento_operativo_cerrado_caja_u45_conservada",
        "cambia_caja_exterior_u45": cambia_caja_exterior,
        "hipotesis_movilidad": {
            "reparto_modal_base_alpha": ALPHA_OPERATIVO,
            "fundamento": (
                "Polígono industrial periurbano en España (DGT/IDAE): predominio del coche "
                "privado (~85-90 %) con ocupación media ~1,06-1,15 pers./vehículo -> alpha = 0,85; "
                "se contrasta sensibilidad conservadora alpha = 1,00."
            ),
            "criterio_pmr_proyecto": (
                "Se adopta 1 plaza accesible por cada 33 plazas o fracción como criterio conservador "
                "de proyecto, tomando como referencia DB-SUA 9 §1.2.3.2.b. Para otros usos se aplica "
                "el apartado c cuando corresponda. Módulo de proyecto: 5,00 x 2,20 m, con zona "
                "lateral de transferencia de 1,50 m individual o compartida entre dos plazas contiguas."
            ),
        },
        "escenarios_demanda": {
            "operativo_base": esc_operativo,
            "operativo_conservador_alpha_100": esc_op_100,
            "envolvente_sup08_alpha_085": esc_env_085,
            "cribado_envolvente_alpha_100": esc_env_100,
            "sensibilidad_H_RES_01_alpha_085": esc_hres_085,
        },
        "geometria_en_plano_banda_sur_u45": {
            "frente_disponible_m": largo_nave_m,
            "fondo_disponible_m": fondo_banda_m,
            "superficie_bruta_banda_m2": superficie_banda_m2,
            "fondo_desglose_m": fondo_desglose,
            "plazas_pmr_trazadas": pmr_trazadas,
            "plazas_estandar_trazadas": estandar_trazadas,
            "ancho_modulos_pmr_fila_1_m": round(largo_pmr_m, 2),
            "zonas_transferencia_fila_1": zonas_transferencia,
            "plazas_totales_trazadas": total_trazadas,
            "margen_sobre_demanda_operativa_plazas": total_trazadas - esc_operativo["plazas_totales_requeridas"],
            "margen_sobre_alpha_100_plazas": total_trazadas - esc_op_100["plazas_totales_requeridas"],
            "superficie_bruta_por_plaza_trazada_m2": round(superficie_banda_m2 / total_trazadas, 2),
            "itinerarios_peatonales_protegidos": (
                "Corredor perimetral de 2,0 m junto a vial PCI Sur + acera de 2,5 m hasta acceso SUP-08 + "
                "2 andenes longitudinales de 2,0 m y 2 pasos transversales protegidos de 2,5 m, "
                "físicamente separados del tráfico pesado Oeste y del acceso de catering."
            ),
        },
        "efecto_sobre_caja_parcela": {
            "caja_base_u45_m2": float(caja_base["superficie_m2"]),
            "caja_sensibilidad_u45_m2": float(caja_sens["superficie_m2"]),
            "decision": (
                "Se mantienen intactas las cajas exteriores de U-45 comercial (44.151,20 m² base y "
                "46.652,80 m² sensibilidad): la demanda operativa (228 plazas, 264 a alpha=1,00) "
                "encaja con holgura dentro de las 274 plazas geométricamente comprobadas en 193,0 x 44,0 m."
            ),
        },
        "fuentes_sha256": {
            ruta: datos.digest(ruta)
            for ruta in (COBERTURA_TURNO, VALIDACION_SUP08, ENCAJE_COMERCIAL)
        },
    }


def main() -> None:
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    op = res["escenarios_demanda"]["operativo_base"]
    geo = res["geometria_en_plano_banda_sur_u45"]
    print(
        f"Guardado {DESTINO} | Demanda operativa: {op['plazas_totales_requeridas']} plazas "
        f"(PMR según criterio de proyecto: {op['plazas_pmr_segun_criterio_proyecto']}) | "
        f"Capacidad calculada: {geo['plazas_totales_trazadas']} "
        f"({geo['plazas_pmr_trazadas']} PMR) | Cambia caja U-45: {res['cambia_caja_exterior_u45']}"
    )


if __name__ == "__main__":
    main()
