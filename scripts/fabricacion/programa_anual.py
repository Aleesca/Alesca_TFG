"""Programa anual y supuestos de capacidad que comparten los cálculos de fabricación."""

BUENAS_ANUALES = 300_000  # Por familia.
ENTRADAS_ANUALES = 303_461  # Por familia, con la reserva estadística de rechazo.
HORAS_ANUALES = 5_640
PIEZAS_BASTIDOR = 12
CALIDAD_ESTIMADA = 1 - 164 / 17_441
DISPONIBILIDAD_MAQUINA_VDI3423 = 0.996
DISPONIBILIDAD_MAQUINA_ZF = 0.980
# Puestos sin avería de máquina: los limita el trabajo de la persona.
FRACCION_MANUAL_UTILIZABLE = 0.85
MANUALES_CIGUENAL = frozenset({"recepcion_ciguenal", "control_final_OP140"})
RECURSOS_MANUALES = MANUALES_CIGUENAL | {
    "recepcion",
    "banco_culata",
    "metrologia_culata",
    "banco_tapa",
    "control_tapa",
}
