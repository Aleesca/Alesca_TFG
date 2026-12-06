"""Calcula el tiempo axial básico de los diez taladros de la brida."""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
SOURCE = (
    ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
)
DEST = ROOT / "data/fabricacion/resultados/taladrado-brida-ciguenal.json"


def main():
    """Publica el tiempo incremental de taladrado y su sensibilidad al avance."""
    diametro, angulo, espesor = 10.0, 135.0, 16.7
    punta = (diametro / 2) / math.tan(math.radians(angulo / 2))
    salida = 1.0
    recorrido = espesor + punta + salida
    avance = 840.0
    tiempo_corte = 10 * recorrido / avance * 60
    tiempo_posicionado = 10 * 2.0
    cambio = 12.0
    resultado = {
        "alcance": "Tiempo básico de avance axial programado, sin movimientos auxiliares ni tiempo de ciclo completo.",
        "geometria": SOURCE.relative_to(ROOT).as_posix(),
        "geometria_sha256": datos.digest(SOURCE),
        "fuente_herramienta": "https://www.nachi.de/media/2023-05-02_ne-23016_tool_aquarevo_micro_bro_en_web.pdf",
        "herramienta": "Nachi AquaREVO AQRVDS 9198601000; Ø10 mm, punta 135°, longitud de corte 43 mm",
        "condicion": "42CrMo4 20–30 HRC como hipótesis de estudio, lubricación soluble; valores de catálogo sin acreditación de dureza del lote",
        "numero_agujeros": 10,
        "estado_previo": "Caras exterior F002 e interior F170 refrentadas a su posición final sobre la preforma con reservas axiales",
        "espesor_brida_mm": espesor,
        "longitud_punta_ideal_mm": punta,
        "salida_adicional_hipotesis_mm": salida,
        "recorrido_por_agujero_mm": recorrido,
        "giro_rpm": 2500,
        "avance_mm_min": avance,
        "tiempo_avance_s": tiempo_corte,
        "auxiliares_hipotesis": {
            "posicion_aproximacion_retirada_s_por_agujero": 2.0,
            "cambio_herramienta_s": cambio,
            "control_pasante_visual_diez_agujeros_s": 30.0,
        },
        "ocupacion_incremental_maquina_s": tiempo_corte + tiempo_posicionado + cambio,
        "alcance_ocupacion": "Excluye carga, amarre, palpado y preparación de lote compartidos; el control manual se realiza después en puesto separado. No es tiempo de ciclo completo.",
        "sensibilidad": "Con avance reducido a la mitad, el tiempo axial básico se duplica; no incluye las retiradas y reentradas de un ciclo de desahogo.",
        "tiempo_avance_mitad_s": 10 * recorrido / (avance / 2) * 60,
    }
    datos.save(DEST, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
