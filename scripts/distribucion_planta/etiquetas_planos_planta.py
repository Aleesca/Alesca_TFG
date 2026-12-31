"""Nombres de uso para los planos de distribución de planta."""

from textwrap import wrap

ZONAS = {
    "ASEO-T2": "Aseos de taller",
    "ASEO-T3": "Aseos de taller",
    "ALM-ENT": "Almacén de entrada",
    "ALM-PT": "Almacén de producto terminado",
    "BASE-MAN-CUL": "Base de manutención de culatas",
    "CUL-02": "Desbarbado de culatas",
    "CUL-03": "Lavado de culatas",
    "CUL-04": "Control final de culatas",
    "TAP-01": "Mecanizado de tapas",
    "TAP-01-1": "Mecanizado de tapas",
    "TAP-01-2": "Mecanizado de tapas",
    "TAP-02": "Desbarbado de tapas",
    "TAP-03": "Lavado de tapas",
    "TAP-04": "Control final de tapas",
    "REC-AL": "Recepción técnica de aluminio",
    "REC-AL-1": "Recepción técnica de aluminio",
    "REC-AL-2": "Recepción técnica de aluminio",
    "OP-10": "Inspección de forjas",
    "OP-15": "Centrado por masas",
    "OP-20": "Torneado de preparación",
    "OP-20-1": "Torneado de preparación",
    "OP-20-2": "Torneado de preparación",
    "OP-20-RES": "Reserva de segundo torno OP-20",
    "RES-TAP-01": "Reserva de expansión de tapas",
    "RES-CUL-BRUTO": "Reserva de expansión planeado",
    "RES-CUL-A": "Reserva de expansión caras y apoyos",
    "RES-CUL-CIERRES": "Reserva de expansión guías y asientos",
    "RES-OP-60": "Reserva de expansión taladrado",
    "OP-30-50": "Torneado y fresado",
    "OP-60-110": "Taladrado y remate",
    "OP-70": "Temple por inducción",
    "OP-80": "Hornos de revenido",
    "OP-90": "Rectificado de cigüeñales",
    "OP-95": "Reserva de superacabado",
    "OP-100": "Acabado de extremos",
    "OP-120": "Lavado de galerías",
    "OP-130": "Equilibrado",
    "OP-140": "Control final de cigüeñales",
    "SUP-01-07-OP-IN": "Muelles de recepción",
    "SUP-01-07-OP-OUT": "Muelles de expedición",
    "SUP-03": "Laboratorio de metrología",
    "SUP-04": "Utillajes y mantenimiento",
    "SUP-05-06": "Residuos y salas técnicas",
    "SUP-08-COM": "Comedor",
    "SUP-08-OFF": "Cocina",
    "SUP-08-PB": "Vestuarios y oficinas",
    "ESP-CUL-B-OUT": "Espera de salida del planeado inferior",
    "ESP-CUL-A-IN": "Espera de entrada al mecanizado de caras y apoyos",
    "ESP-CUL-A-OUT": "Espera de salida del mecanizado de caras y apoyos",
    "ESP-CUL-C-IN": "Espera de entrada al mecanizado de guías y asientos",
    "WIP-CUL-1": "Acopio de culatas mecanizadas",
    "WIP-TAP-1": "Acopio de tapas mecanizadas",
    "WIP-CIG-1": "Acopio de forjas liberadas",
    "WIP-CIG-2A": "Carga de cestas para revenido",
    "WIP-CIG-2B": "Enfriamiento de cigüeñales",
    "WIP-CIG-3": "Acopio previo al lavado de galerías",
    "Q-REC-AL": "Cuarentena de recepción de aluminio",
    "Q-REC-FE": "Cuarentena de forjas",
    "Q-CUL": "Cuarentena de culatas",
    "Q-TAP": "Cuarentena de tapas",
    "Q-CIG-90": "Cuarentena de rectificado",
    "Q-CIG-120": "Cuarentena de lavado de galerías",
    "Q-CIG-FIN": "Cuarentena final de cigüeñales",
    "PED-E": "Paso peatonal este",
    "PED-N-AL": "Paso peatonal de la zona de aluminio",
    "PED-N-CIG1": "Paso peatonal de la zona de cigüeñales",
    "PED-N-CIG2": "Paso peatonal de la zona de cigüeñales",
    "PED-N-CIG3": "Paso peatonal de la zona de cigüeñales",
    "PED-PROD-W": "Acceso peatonal a producción",
    "PED-SUP-E": "Paso peatonal al este de vestuarios",
    "PED-SUP-N": "Paso peatonal al norte de vestuarios",
    "PED-SUP-W": "Enlace peatonal oeste",
    "TRUNK-AL-C": "Pasillo central de aluminio",
    "TRUNK-CIG": "Pasillo de cigüeñales",
    "TRUNK-CIG-M": "Pasillo central de cigüeñales",
    "TRUNK-DIV-W": "Separación entre muelles",
    "TRUNK-E": "Pasillo norte del almacén de producto terminado",
    "TRUNK-E-INT": "Pasillo interior este",
    "TRUNK-MID1": "Pasillo de servicio a recepción",
    "TRUNK-MID2": "Pasillo de retorno a almacenes",
    "TRUNK-N": "Pasillo técnico norte",
    "TRUNK-N-E": "Pasillo norte de cigüeñales",
    "TRUNK-S-AL": "Pasillo sur de aluminio",
    "TRUNK-S-E": "Pasillo sureste",
    "TRUNK-SEP-FE": "Pasillo de separación entre aluminio y acero",
    "TRUNK-W-HOR": "Pasillo transversal oeste",
    "TRUNK-W-INT": "Pasillo interior oeste",
    "TRUNK-W-REC": "Pasillo oeste de recepción",
    "BR-CIG": "Ramal de cigüeñales",
    "BR-FE-E": "Enlace este de la zona de acero",
    "BR-CORE": "Ramal central",
    "BR-U-E": "Ramal este",
}

ROTULOS_BREVES = {
    "REC-AL": "Recepción",
    "REC-AL-1": "Recepción",
    "REC-AL-2": "Recepción",
    "OP-10": "Inspección",
    "OP-15": "Centrado",
    "OP-20": "Torno",
    "OP-20-1": "Torno",
    "OP-20-2": "Torno",
    "OP-20-RES": "Reserva OP-20",
    "RES-TAP-01": "Reserva TAP-01",
    "RES-CUL-BRUTO": "Reserva CUL-01",
    "RES-CUL-A": "Reserva CUL-A",
    "RES-CUL-CIERRES": "Reserva cierres",
    "RES-OP-60": "Reserva OP-60",
    "OP-140": "Control final",
    "TAP-04": "Control de tapas",
    "WIP-CIG-1": "Forjas",
    "WIP-CIG-2A": "Cestas",
}

CRUCES_I = (
    "Cruce de recepción de aluminio",
    "Cruce de entrada de forjas",
    "Cruce de retirada de viruta",
    "Paso peatonal de aluminio",
    "Paso peatonal entre aluminio y acero",
    "Paso peatonal de cigüeñales",
)
CRUCES_U = (
    "Interfaz entre muelles de recepción y expedición",
    "Cruce de recepción de aluminio",
    "Cruce de retorno a producto terminado",
    "Cruce de ida y retorno de cigüeñales",
    "Paso peatonal desde vestuarios",
    "Paso este entre aluminio y acero",
    "Paso este de cigüeñales",
)


def nombre_zona(identificador: str) -> str:
    """Devuelve la etiqueta legible en plano para un identificador de zona."""
    if identificador.startswith("CUL-01"):
        return "Mecanizado de culatas"
    if identificador.startswith("CUL-BRUTO-"):
        return "Planeado inferior de culatas"
    if identificador.startswith("CUL-A-"):
        return "Caras y apoyos de culata"
    if identificador.startswith("CUL-CIERRES-"):
        return "Mecanizado de guías y asientos"
    if identificador.startswith("BR-AL"):
        return "Ramal de la zona de aluminio"
    if identificador.startswith("BR-CIG-E"):
        return "Enlace este de cigüeñales"
    if identificador.startswith("BR-U") and identificador != "BR-U-E":
        return "Ramal de acceso a mecanizado"
    return ZONAS[identificador]


NOMBRES_CRUCES = {
    f"CR-{variante}-{numero:02d}": nombre
    for variante, nombres in (
        (
            "I",
            (
                *CRUCES_I[:4],
                "Cruce de maniobras de cigüeñales",
                CRUCES_I[4],
                "Paso norte de cigüeñales",
                CRUCES_I[5],
            ),
        ),
        ("U", CRUCES_U),
        ("I-COM", CRUCES_I),
        ("U-COM", (*CRUCES_U, "Paso este del pasillo técnico")),
    )
    for numero, nombre in enumerate(nombres, 1)
}


def ajustar_rotulo(
    identificador: str, nombre: str, ancho: float, alto: float
) -> tuple[list[str], int, int]:
    """Ajusta palabras completas al rectángulo con márgenes y giro opcional."""
    nombres = (
        (nombre, ROTULOS_BREVES[identificador]) if identificador in ROTULOS_BREVES else (nombre,)
    )
    for rotulo in nombres:
        palabra_mas_larga = max(map(len, rotulo.split()))
        for fuente in (8, 7):
            for giro, espacio, altura in ((0, ancho, alto), (-90, alto, ancho)):
                max_caracteres = int((espacio - 2) / (0.61 * fuente))
                if max_caracteres < palabra_mas_larga:
                    continue
                lineas = wrap(
                    rotulo, width=max_caracteres, break_long_words=False, break_on_hyphens=False
                )
                if (fuente + 1) * len(lineas) + 2 <= altura:
                    return lineas, giro, fuente
    return [], 0, 8
