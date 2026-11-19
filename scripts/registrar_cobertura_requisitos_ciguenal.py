"""Verifica la cobertura de las 176 caras y registra los requisitos nominales de estudio del cigüeñal."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/definicion-piezas/resultados/ciguenal-fusion.json"
DEST_COBERTURA = (
    ROOT / "data/definicion-piezas/resultados/cobertura-caras-ciguenal.json"
)
DEST_REQUISITOS = (
    ROOT / "data/definicion-piezas/resultados/requisitos-completos-ciguenal.json"
)

SUBZONAS = [
    ("CIG-1", "5 apoyos principales", "Mecanizada", [95, 111, 139, 155, 174]),
    (
        "CIG-1",
        "9 acuerdos R1,5 de apoyos",
        "Mecanizada",
        [96, 109, 112, 137, 140, 153, 156, 166, 175],
    ),
    (
        "CIG-1",
        "9 hombros planos anulares de apoyos",
        "Mecanizada",
        [94, 108, 110, 136, 138, 152, 154, 165, 173],
    ),
    ("CIG-2", "4 muñequillas", "Mecanizada", [103, 125, 147, 163]),
    (
        "CIG-2",
        "8 acuerdos R1,5 de muñequillas",
        "Mecanizada",
        [101, 104, 123, 126, 145, 148, 161, 164],
    ),
    (
        "CIG-2",
        "8 hombros planos anulares de muñequillas",
        "Mecanizada",
        [100, 102, 122, 124, 144, 146, 160, 162],
    ),
    (
        "CIG-3",
        "Brida caras F002/F170 y cilindro exterior F003",
        "Mecanizada",
        [2, 3, 170],
    ),
    (
        "CIG-3",
        "10 agujeros pasantes Ø10 de brida",
        "Mecanizada",
        [1, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    ),
    ("CIG-4", "Nariz F000/F069/F068 y cono F067", "Mecanizada", [0, 67, 68, 69]),
    ("CIG-5", "Red galería CIG-5-1", "Interior", [70, 71, 72, 73, 74]),
    ("CIG-5", "Red galería CIG-5-2", "Interior", [75, 76, 77, 78, 79, 80, 81]),
    ("CIG-5", "Red galería CIG-5-3", "Interior", [82, 83, 84, 85, 86, 87, 88]),
    ("CIG-5", "Red galería CIG-5-4", "Interior", [89, 90, 91, 92, 93]),
    (
        "CIG-6",
        "Collar Ø71 y acuerdo exterior brida-apoyo 1",
        "Conservada de forja",
        [171, 172],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 1",
        "Conservada de forja",
        [13, 14, 15, 16, 17, 18, 19, 20, 167, 168, 169],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 2",
        "Conservada de forja",
        [21, 22, 23, 24, 25, 26, 27, 28, 157, 158, 159],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 3",
        "Conservada de forja",
        [29, 30, 31, 32, 33, 34, 35, 36, 149, 150, 151],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 4",
        "Conservada de forja",
        [37, 38, 39, 40, 41, 42, 43, 44, 141, 142, 143],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 5",
        "Conservada de forja",
        [45, 46, 47, 127, 128, 129, 130, 131, 132, 133, 134, 135],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 6",
        "Conservada de forja",
        [48, 49, 50, 113, 114, 115, 116, 117, 118, 119, 120, 121],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 7",
        "Conservada de forja",
        [51, 52, 53, 54, 55, 56, 57, 58, 105, 106, 107],
    ),
    (
        "CIG-6",
        "Brazo y contrapeso 8",
        "Conservada de forja",
        [59, 60, 61, 62, 63, 64, 65, 66, 97, 98, 99],
    ),
]


def main():
    """Verifica la partición completa de caras y publica cobertura y requisitos."""
    faces = datos.load(SOURCE, pointer="/faces")
    if len(faces) != 176:
        raise ValueError(f"Se esperaban 176 caras, leídas {len(faces)}")
    assigned = [idx for _, _, _, lst in SUBZONAS for idx in lst]
    if len(assigned) != 176 or set(assigned) != set(range(176)):
        raise ValueError(
            "La partición de caras no cubre exactamente F000..F175 sin duplicados"
        )

    for idx in [
        96,
        109,
        112,
        137,
        140,
        153,
        156,
        166,
        175,
        101,
        104,
        123,
        126,
        145,
        148,
        161,
        164,
    ]:
        if faces[idx]["type"] != "Torus":
            raise ValueError(f"F{idx:03d} no es Torus")
    for idx in [99, 107, 115, 120, 131, 135, 143, 151, 159, 169, 172]:
        if faces[idx]["type"] != "Torus":
            raise ValueError(f"F{idx:03d} collar exterior no es Torus")
    if faces[67]["type"] != "Cone":
        raise ValueError("F067 no es Cone")

    por_familia = {}
    por_tratamiento = {}
    subzonas_out = []
    for fam, nombre, trat, lst in SUBZONAS:
        por_familia[fam] = por_familia.get(fam, 0) + len(lst)
        por_tratamiento[trat] = por_tratamiento.get(trat, 0) + len(lst)
        subzonas_out.append(
            {
                "familia": fam,
                "subzona": nombre,
                "tratamiento": trat,
                "num_caras": len(lst),
                "caras": [f"F{i:03d}" for i in lst],
            }
        )

    cobertura = {
        "alcance": "Partición exhaustiva de las 176 caras de Ciguenal.step (Cuerpo1) por familia y tratamiento de estudio.",
        "fuente_geometria": SOURCE.relative_to(ROOT).as_posix(),
        "fuente_geometria_sha256": datos.digest(SOURCE),
        "total_caras": len(faces),
        "recuento_por_familia": por_familia,
        "recuento_por_tratamiento": por_tratamiento,
        "subzonas": subzonas_out,
        "nota_collares_y_equilibrado": (
            "Los 17 collares cilíndricos Ø71 mm (R=35,5 mm) y los 11 toros exteriores R=37,0 mm quedan en estado conservado de forja "
            "(reserva radial 0,0 mm en preforma-ciguenal-reservas-axiales.step). Sobre los arcos exteriores Ø160 mm de contrapesos "
            "(F017/F027/F055/F065 en -Z y F029/F039/F045/F048 en +Z) se autoriza taladrado radial de corrección de equilibrado cuando sea necesario."
        ),
    }
    datos.save(DEST_COBERTURA, cobertura, ensure_ascii=False, indent=2)

    normas_aenormas = [
        {
            "codigo": "UNE-EN ISO 13715:2019",
            "equivalencia": "ISO 13715:2017",
            "estado_aenormas": "Vigente (01/11/2019)",
            "uso_estudio": "Especificación de aristas exteriores [-0,20; 0,0] mm, bocas de galerías [-0,30; -0,05] mm y rincón interior vivo F068-F069 [0,0; +0,20] mm.",
        },
        {
            "codigo": "UNE-EN ISO 22081:2023",
            "equivalencia": "ISO 22081:2021",
            "estado_aenormas": "Vigente (08/02/2023)",
            "uso_estudio": "Especificaciones geométricas generales; sustituye a UNE-EN 22768-2:1994 (Anulada 08/02/2023) y evita usar ISO 2768-1:1989 (Anulada 09/11/2026).",
        },
        {
            "codigo": "ISO 16232:2018",
            "equivalencia": "ISO 16232:2018",
            "estado_aenormas": "Vigente (12/12/2018)",
            "uso_estudio": "Marco metodológico para limpieza técnica de componentes de automoción (no confundir con UNE-EN 16232 de columpios).",
        },
        {
            "codigo": "ISO 21940-11:2016 + Amd 1:2022",
            "equivalencia": "ISO 21940-11",
            "estado_aenormas": "Vigente (solo catálogo AENOR)",
            "uso_estudio": "Marco de referencia de equilibrado de rotores rígidos para fijar la hipótesis de estudio 15,0 g·mm/plano.",
        },
        {
            "codigo": "UNE-EN ISO 18203:2022",
            "equivalencia": "ISO 18203:2016 (ISO 18203:2026 Vigente en ISO)",
            "estado_aenormas": "Vigente (UNE)",
            "uso_estudio": "Marco para medición metalográfica de profundidad de capa endurecida por inducción (450 HV).",
        },
        {
            "codigo": "UNE-EN ISO 6411:1998",
            "equivalencia": "ISO 6411:1982",
            "estado_aenormas": "Vigente (11/08/1998)",
            "uso_estudio": "Referencia de taladros de centrado; la ruta nominal prescinde de centros permanentes/temporales mediante pistas Ø64,8.",
        },
    ]

    requisitos = {
        "alcance": "Requisitos nominales completos de estudio del cigüeñal a 20 °C con cuotas U; hipótesis de planificación, no plano de motor aprobado.",
        "fuente_cobertura": DEST_COBERTURA.relative_to(ROOT).as_posix(),
        "fuente_cobertura_sha256": datos.digest(DEST_COBERTURA),
        "referencias": {
            "A": "Eje común de los apoyos extremos F174 y F095",
            "B": "Plano frontal extremo de brida F002 (x = -656,70 mm)",
            "C": "Plano semiinfinito que contiene A y el eje de F163 (z = +44,0 mm, fase 0°)",
        },
        "regla_control": "Intervalo [L; H]: aceptar si L+U <= medida <= H-U. Máximo T: aceptar si medida+U <= T.",
        "normas_verificadas_aenormas": normas_aenormas,
        "criterios_adicionales": [
            {
                "id": "coaxialidad_apoyos_intermedios",
                "caras": ["F155", "F139", "F111"],
                "unidad": "mm",
                "maximo": 0.015,
                "U": 0.003,
                "nota": "Respecto a A",
            },
            {
                "id": "paralelismo_munequillas",
                "caras": ["F163", "F147", "F125", "F103"],
                "unidad": "mm",
                "maximo": 0.010,
                "U": 0.002,
                "nota": "En 38 mm respecto a A",
            },
            {
                "id": "anchura_hombros_apoyo_central_empuje",
                "caras": ["F138", "F136"],
                "nominal_mm": 34.0,
                "intervalo": [33.96, 34.04],
                "U": 0.006,
                "salto_axial_max_mm": 0.015,
                "Ra_max_um": 0.8,
            },
            {
                "id": "anchura_hombros_apoyos_F155_F111",
                "caras": ["F154", "F152", "F110", "F108"],
                "nominal_mm": 34.0,
                "intervalo": [33.94, 34.06],
                "U": 0.006,
                "salto_axial_max_mm": 0.030,
                "Ra_max_um": 1.6,
            },
            {
                "id": "anchura_hombros_apoyo_F174",
                "caras": ["F173", "F165"],
                "nominal_mm": 72.0,
                "intervalo": [71.92, 72.08],
                "U": 0.006,
                "salto_axial_max_mm": 0.030,
                "Ra_max_um": 1.6,
            },
            {
                "id": "anchura_hombros_munequillas",
                "caras": [
                    "F162",
                    "F160",
                    "F146",
                    "F144",
                    "F124",
                    "F122",
                    "F102",
                    "F100",
                ],
                "nominal_mm": 41.0,
                "intervalo": [40.95, 41.05],
                "U": 0.006,
                "perpend_max_mm": 0.025,
                "Ra_max_um": 0.8,
            },
            {
                "id": "acuerdos_R1_5",
                "caras": [
                    "F096",
                    "F109",
                    "F112",
                    "F137",
                    "F140",
                    "F153",
                    "F156",
                    "F166",
                    "F175",
                    "F101",
                    "F104",
                    "F123",
                    "F126",
                    "F145",
                    "F148",
                    "F161",
                    "F164",
                ],
                "unidad": "mm",
                "intervalo_radio": [1.35, 1.65],
                "U_radio": 0.020,
                "escalon_max_mm": 0.010,
                "Ra_max_um": 0.8,
                "guarda_induccion_mm": [1.5, 2.5],
            },
            {
                "id": "nariz_F069",
                "unidad": "mm",
                "intervalo_diametro": [31.984, 32.000],
                "U_diam": 0.002,
                "redondez_max": 0.005,
                "conicidad_max": 0.010,
                "coaxialidad_A_max": 0.020,
                "Ra_max_um": 0.8,
            },
            {
                "id": "frente_F000_longitud_total",
                "unidad": "mm",
                "intervalo_longitud": [726.50, 726.90],
                "U_long": 0.030,
                "perpend_A_max": 0.050,
                "Ra_max_um": 3.2,
            },
            {
                "id": "hombro_F068_y_rincon_vivo",
                "caras": ["F068", "F069"],
                "pos_axial_B_intervalo": [580.60, 580.80],
                "salto_axial_max": 0.020,
                "Ra_max_um": 1.6,
                "arista_ISO_13715_intervalo_mm": [0.0, 0.20],
                "U_arista_mm": 0.030,
            },
            {
                "id": "cono_F067",
                "semiangulo_deg": [44.5, 45.5],
                "perfil_superficie_max_mm": 0.10,
                "U_perfil_mm": 0.015,
                "Ra_max_um": 1.6,
            },
            {
                "id": "brida_F003_F002_F170",
                "diametro_F003": [151.95, 152.05],
                "coax_F003_max": 0.030,
                "espesor_F002_F170": [16.65, 16.75],
                "planitud_F002_max": 0.015,
                "salto_F002_max": 0.020,
                "Ra_F002_max_um": 0.8,
                "paralel_F170_max": 0.040,
                "Ra_F170_max_um": 3.2,
            },
            {
                "id": "aristas_exteriores_y_bocas",
                "exteriores_y_brida_ISO_13715_mm": [-0.20, 0.0],
                "bocas_galerias_CIG5_ISO_13715_mm": [-0.30, -0.05],
                "U_mm": 0.050,
            },
            {
                "id": "equilibrado_dinamico",
                "planos": 2,
                "desequilibrio_max_plano_g_mm": 15.0,
                "U_g_mm": 1.5,
                "correccion_autorizada": "Taladrado radial Ø8-12 mm en arcos Ø160 mm de contrapesos (ligamento >= 8,0 mm a CIG-5 y >= 3,0 mm a caras laterales) seguido de desbarbado y re-lavado",
            },
            {
                "id": "limpieza_tecnica",
                "masa_total_max_mg": 5.0,
                "U_masa_mg": 0.5,
                "subcuota_galerias_max_mg": 1.5,
                "particula_metalica_max_um": 100.0,
                "particula_no_metalica_max_um": 200.0,
                "U_tamano_um": 10.0,
                "blanco_max_frac": 0.10,
                "recuperacion_min_frac": 0.90,
                "decaimiento_max_frac": 0.10,
            },
        ],
    }
    datos.save(DEST_REQUISITOS, requisitos, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST_COBERTURA.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DEST_REQUISITOS.relative_to(ROOT).as_posix()}")
    print("Familias:", por_familia, "| Tratamientos:", por_tratamiento)


if __name__ == "__main__":
    main()
