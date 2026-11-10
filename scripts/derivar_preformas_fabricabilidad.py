"""Resume la revisión de preformas; no genera sólidos ni valores de stock.

Uso: scripts/uv.ps1 run --locked python scripts/derivar_preformas_fabricabilidad.py
"""

import hashlib
import json
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
BASE = "data/definicion-piezas/resultados/"
SOURCES = "data/fabricacion/fuentes/preformas-fabricabilidad/"


def read(path):
    return _datos_sqlite.load(ROOT / path)


def digest(path):
    return hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()


def zone(identity, received, transformed, delivered, stock_basis, references):
    return {
        "id": identity,
        "entrada_propuesta": received,
        "transformacion_en_planta": transformed,
        "entrega": delivered,
        "sobrematerial_mm": None,
        "fundamento_para_dimensionarlo": stock_basis,
        "referencias": references,
        "estado": "Propuesta condicionada, sin cotas de entrada liberadas",
    }


def main():
    measurement = read(BASE + "fabricabilidad-fusion.json")
    codigos_historicos = {}
    for path, expected in measurement["huellas_sha256"].items():
        if path in {"scripts/fusion_interfaces_piezas.py", "scripts/fusion_preformas_fabricabilidad.py"} and not _datos_sqlite.exists(ROOT / path):
            codigos_historicos[path] = expected
            continue
        assert digest(path) == expected, path
    assert len(measurement["culata"]) == 8
    assert len(measurement["ciguenal"]) == 4
    assert (
        measurement["document_modified_before"]
        == measurement["document_modified_after"]
    )
    sources = read(SOURCES + "fuentes.json")
    for source in sources["fuentes"]:
        assert digest(SOURCES + source["archivo"]).lower() == source["sha256"].lower()
    source_ids = {s["id"] for s in sources["fuentes"]}
    assert {
        "iso-8062-3-2023",
        "fia-product-design-guide-for-forging",
        "feuer-powertrain-oil-gallery-drilling",
    } <= source_ids
    head_zones = [
        zone(
            "PF-CUL-01/CUL-1",
            "Caras de unión coladas con reserva local por definir",
            "Mecanizar planos de unión",
            "Caras según plano de bloque, junta y cierres pendientes",
            "Cadena de tolerancias de fundición, posición/variación de caras, estado T5 recibido y condición de sellado",
            ["F784", "F255", "F258", "iso-8062-3-2023"],
        ),
        zone(
            "PF-CUL-01/CUL-2-G",
            "Salientes para guías; núcleo, taladro previo o macizo por acordar",
            "Crear alojamiento del diámetro exterior de la guía elegida; conservar pared suficiente",
            "Cuerpo sin guías, con alojamiento dimensionado y aceptado respecto de referencias físicas pendientes",
            "Guía exterior, retención, apoyo/longitud, espesor residual y variación del núcleo si existe; Ø3,5 no es alojamiento y Ø12 es exterior",
            ["F693-F700", "fabricabilidad-fusion.json#/culata"],
        ),
        zone(
            "PF-CUL-01/CUL-2-A",
            "Material local alrededor de la futura caja de asiento",
            "Crear diámetro, profundidad y fondo del alojamiento del inserto elegido",
            "Cuerpo sin insertos; contacto y acabado de válvula corresponden al montaje externo",
            "Inserto exterior, apoyo axial, retención, espesor y relación con eje de guía; Ø30/34 no son cajas aceptadas",
            ["F592-F599", "aera-valve-seat-press-fit-guidelines"],
        ),
        zone(
            "PF-CUL-01/CUL-3-6",
            "Conductos/cavidades a identificar en el plano de fundición; machos por definir",
            "Conservar como coladas solo las zonas expresamente identificadas; definir interfaces de boca que se mecanizan",
            "Circuitos identificados, limpios y con aceptación de integridad por definir",
            "Desplazamiento de machos y espesor mínimo funcional; no se engrosan todas las paredes internas",
            ["CUL-3", "CUL-6", "iso-8062-3-2023"],
        ),
        zone(
            "PF-CUL-01/CUL-4",
            "Reserva localizada en futuros apoyos de distribución",
            "Transformación condicionada al cierre conjugado del apoyo",
            "Geometría completa del apoyo y criterios de aceptación pendientes",
            "Cierre, eje y ajuste del conjunto; Ø11 parcial no determina alojamiento completo",
            ["F257", "F329", "F638"],
        ),
        zone(
            "PF-CUL-01/CUL-5",
            "Zonas de fijación macizas o prenucleadas según acuerdo pendiente",
            "Crear fijaciones/centradores/conexiones solo tras asignar función",
            "Roscas, tamaños, posición y aristas según interfaces por definir",
            "Diámetro terminado, espesor local y eventual posición del prenúcleo; cilindro liso no prueba rosca",
            ["F000", "F006", "F015"],
        ),
    ]
    crank_zones = [
        zone(
            "PF-CIG-01/CIG-1-2",
            "Apoyos y muñequillas con reserva radial y axial diferenciadas",
            "Mecanizar, aplicar inducción localizada y acabar según requisitos pendientes",
            "Nominales Ø64/Ø60, e=44 mm; tamaño, textura, capa y deformación admisible pendientes",
            "Variación de forja/+QT, capa a retirar y reserva para acabado posterior a inducción, sin sumar desviaciones dos veces",
            [
                "F095",
                "F111",
                "F139",
                "F155",
                "F174",
                "F103",
                "F125",
                "F147",
                "F163",
                "fia-product-design-guide-for-forging",
            ],
        ),
        zone(
            "PF-CIG-01/CIG-3-4",
            "Brida y extremo con reserva radial/axial local; fijaciones propuestas macizas",
            "Transformar caras, diámetros y fijaciones tras cerrar conjugados",
            "Brida, extremo y uniones con ajustes/tolerancias pendientes",
            "Centrado y transmisión de par, dimensiones útiles, variación de forja y +QT",
            ["F002", "F003", "F069"],
        ),
        zone(
            "PF-CIG-01/CIG-5",
            "Propuesta: preforma maciza en las zonas de los futuros conductos",
            "Crear comunicación según revisión de conductos que se apruebe; eliminar rebabas y residuos",
            "Cuatro comunicaciones independientes apoyo-muñequilla; geometría candidata, integridad y limpieza sin validar",
            "El conducto es volumen por crear, no un espesor uniforme de stock; exige comprobar paredes, accesos y función",
            [
                "CIG-5-1",
                "CIG-5-2",
                "CIG-5-3",
                "CIG-5-4",
                "feuer-powertrain-oil-gallery-drilling",
            ],
        ),
        zone(
            "PF-CIG-01/CIG-6",
            "Brazos y contrapesos según contorno de forja, partición, salidas y radios pendientes",
            "Conservar superficies de forja solo donde se autorice; correcciones de equilibrio por definir",
            "Contorno, integridad, radios y equilibrio por especificar",
            "Modalidad de forja, flujo de fibra, desmoldeo, +QT y fatiga; no se convierten todos los radios finales en radios de matriz",
            ["CIG-6", "fia-product-design-guide-for-forging"],
        ),
    ]
    paths = [
        BASE + "fabricabilidad-fusion.json",
        SOURCES + "fuentes.json",
        "scripts/derivar_preformas_fabricabilidad.py",
    ]
    paths += [SOURCES + s["archivo"] for s in sources["fuentes"]]
    summary = {
        "codigo_fusion_historico": {"huellas_sha256": codigos_historicos, "limite": "Código retirado; las huellas proceden de la medición y no se verifican en esta ejecución."},
        "fecha": measurement["fecha_utc"],
        "estado": "Definiciones condicionadas de referencia, no sólidos de preforma ni planos liberados",
        "documents": measurement["documents"],
        "preformas": [
            {
                "id": "PF-CUL-01",
                "revision": 1,
                "material_vigente": "AlSi7MgCu0.5 T5, fundición por gravedad",
                "condicion": "T5 recibido del proveedor; correspondencia EN y propiedades garantizadas pendientes",
                "geometria": "Definición por zonas y parámetros abiertos; sólido no generado",
                "zonas": head_zones,
                "masa_entrada_kg": None,
                "volumen_retirado_mm3": None,
            },
            {
                "id": "PF-CIG-01",
                "revision": 1,
                "material_vigente": "42CrMo4 (1.7225), forjado, recibido +QT",
                "condicion": "Modalidad de forja, sección efectiva y propiedades por sección pendientes; inducción localizada en planta",
                "geometria": "Definición por zonas y parámetros abiertos; sólido no generado",
                "zonas": crank_zones,
                "masa_entrada_kg": None,
                "volumen_retirado_mm3": None,
            },
        ],
        "conductos_directos_rechazados": [
            {
                "id": "P-" + g["id"],
                "estado": g["straight_candidate"]["screening_status"],
                "bocas": g["mouths"],
                "extremos_mm": g["straight_candidate"]["endpoints_mm"],
                "diametro_candidato_mm": 5,
                "longitud_entre_extremos_mm": g["straight_candidate"][
                    "length_between_endpoints_mm"
                ],
                "caras_incidentales_detectadas": g["straight_candidate"][
                    "incidental_boundary_faces"
                ],
                "limite": g["straight_candidate"]["screening_limit"],
            }
            for g in measurement["ciguenal"]
        ],
        "conductos_propuestos": [
            {
                "id": "P-" + g["id"] + "-B",
                "estado": "Propuesta condicionada a revisión de acceso y cierre en zona autorizada",
                "vertices_mm": g["segmented_candidate"]["vertices_mm"],
                "longitudes_tramos_mm": [
                    s["length_between_endpoints_mm"]
                    for s in g["segmented_candidate"]["segments"]
                ],
                "primeros_impactos_sobre_eje_no_son_accesos_acreditados": g[
                    "segmented_candidate"
                ]["middle_axis_boundary_hits"],
                "rayos_con_discrepancias_por_tramo": [
                    s["rays_with_control_differences"]
                    for s in g["segmented_candidate"]["segments"]
                ],
                "cierre": g["segmented_candidate"]["closure_requirement"],
                "limite": g["segmented_candidate"]["limit"],
            }
            for g in measurement["ciguenal"]
        ],
        "sobrematerial": {
            "valores_numericos_adoptados": False,
            "diametro_exterior": "D_preforma = D_entrega + 2*s_radial",
            "alojamiento_prenucleado": "D_prenucleo = D_alojamiento - 2*s_radial, si se adopta prenúcleo",
            "limite": "Relaciones nominales por zona, no cadena completa de tolerancias ni regla para asignar s. No se aplica escalado uniforme.",
        },
        "huellas_sha256": {p: digest(p) for p in paths},
    }
    target = ROOT / BASE / "preformas.json"
    _datos_sqlite.save(target, summary, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(
        json.dumps(
            {
                "resultado": target.relative_to(ROOT).as_posix(),
                "preformas_condicionadas": len(summary["preformas"]),
                "zonas": len(head_zones) + len(crank_zones),
                "conductos_candidatos": len(summary["conductos_propuestos"]),
                "sobremateriales_numericos": False,
                "masas_preforma": None,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
