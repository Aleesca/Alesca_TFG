"""Estimación parcial de fuerzas tangenciales medias para torneado de muñones.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_cargas_torneado_ciguenal.py.
No resuelve reacciones ni deformaciones y no adopta condiciones de producción.
"""

import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "Data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
MATERIAL = ROOT / "Data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/verificacion-paginas-2026-10-28.json"
JOURNALS = ROOT / "Data/fabricacion/soluciones-procesos-posteriores.json"
OUT = ROOT / "Data/fabricacion/cargas-torneado-ciguenal-preliminares.json"


def load(path):
    return _datos_sqlite.load(path)


def main():
    tool, materials, geometry = load(TOOL), load(MATERIAL), load(JOURNALS)
    material = next(x for x in materials["paginas"][0]["filas"] if x["codigo"] == "P2.5.Z.HT")
    kc1, mc = material["kc1_N_mm2"], material["mc"]
    consults = {"apoyo": tool["consultas"][2], "munequilla": tool["consultas"][3]}
    rows = []
    for family, consultation in consults.items():
        recommendation, entry = consultation["resultado_primero"], consultation["entradas"]
        assert recommendation["portaherramientas"] == "DSDNN 2020K 12"
        f, ap, vc = recommendation["fn_mm"], recommendation["ap_mm"], recommendation["vc_m_min"]
        kappa = 45.0
        h = f * math.sin(math.radians(kappa))
        def calc(gamma):
            kc = kc1 * (1 / h) ** mc * (1 - gamma / 100)
            return {"gamma_hipotetico_grados": gamma, "kc_N_mm2": kc,
                    "fuerza_tangencial_media_N": kc * ap * f,
                    "potencia_neta_kW": vc * kc * ap * f / 60000}
        baseline = calc(0)
        dmin, dmax = entry["DME_mm"], entry["DMS_mm"]
        eccentricity = 0 if family == "apoyo" else 44
        f0 = baseline["fuerza_tangencial_media_N"]
        zones = []
        for z in geometry["induccion"]["zonas"]:
            if z["familia"] != family:
                continue
            x0, x1 = z["x_min_mm"], z["x_max_mm"]
            _, y0, z0 = z["origen_mm"]
            assert abs(math.hypot(y0, z0) - eccentricity) < 1e-6
            zones.append({"x_min_mm": x0, "x_max_mm": x1,
                          "eje_yz_mm": [y0, z0],
                          "referencia_x_centro_mm": (x0 + x1) / 2})
        rows.append({"familia": family, "entrada_diametros_mm": [dmin, dmax],
                     "condiciones_consulta": {"avance_mm_rev": f, "profundidad_radial_mm": ap,
                                              "velocidad_m_min": vc, "angulo_posicion_grados": kappa,
                                              "estado": entry["condicion_superficial"]},
                     "h_mm": h, "escenario_central": baseline,
                     "sensibilidad_gamma": [calc(-6), calc(6)],
                     "M_x_tangencial_limites_hipotesis_Nm": [f0 * (dmin / 2 - eccentricity) / 1000,
                                                               f0 * (dmax / 2 + eccentricity) / 1000],
                     "estaciones": zones})
    assert len(rows[0]["estaciones"]) == 5 and len(rows[1]["estaciones"]) == 4
    result = {
        "estado": "estimacion_parcial_no_adoptada_no_ejecutable_como_caso_completo",
        "entradas": {"consulta_corte": TOOL.relative_to(ROOT).as_posix(),
                     "datos_material": MATERIAL.relative_to(ROOT).as_posix(),
                     "geometria": JOURNALS.relative_to(ROOT).as_posix(),
                     "catalogo_portaherramientas": "Data/fuentes/catalogo.json: 81d5a0843f3eeb5d7baa2e32af422f9b667ca5c71d75741ed65bb3fc6229d29e, Sandvik T-Max P DSDNN A158, KAPR 45°",
                     "formulas": "Data/fuentes/catalogo.json: 92eadd2935e3b9619a5e1affea898a5f93d9f86b0fc496692f7fd27e03a77d1a, Sandvik H84"},
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_cargas_torneado_ciguenal.py",
        "hipotesis": "kc1=2000 N/mm² y mc=0,25 son de la categoría Sandvik a 330 HB nominal, fuera de la ventana hipotética de compra 270–320 HBW; no son propiedades ni cotas del lote. ToolGuide consultó 42CrMo4 a 311 HB nominal, no medido. γ=0° es hipótesis para el filo y ±6° es sensibilidad, no ángulo efectivo verificado. Viruta ideal sin correcciones de radio de punta, desgaste ni corte interrumpido.",
        "modelo": "h=f·sin(45°); kc=kc1·h^(-mc)·(1−γ/100); Fc=kc·ap·f; Pc=vc·Fc/60000. Fc es media tangencial ideal, no resultante de tres componentes ni pico. Para referencia O=(centro X de estación,0,0), posición de contacto r=(x−O_x,y_e+R cosφ,z_e+R sinφ) mm y F=(0,−Fc sinφ,Fc cosφ) N. El momento equivalente es r×F/1000 N·m; Mx=Fc·(R+y_e cosφ+z_e sinφ)/1000. Cambiar signo de F invierte el momento; no añadirlo otra vez como par libre. Los límites de Mx varían φ y D independientemente y son rangos geométricos del modelo, no límites de carga física.",
        "familias": rows,
        "pendiente": "La recomendación parte de superficie premecanizada y el caso de muñequilla se consultó como simétrico; no demuestra mecanización excéntrica ni acceso real. Faltan componentes radial y axial, fuerzas de entrada y salida, picos de corte interrumpido, herramienta y soporte montados, precargas y desplazamientos efectivos de lunetas, orientación real del filo, par disponible de máquina, y sensibilidad del material. Se requiere definirlos antes de un caso mecánico ejecutable. No atribuye ensayo ni capacidad de amarre.",
    }
    _datos_sqlite.save(OUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(f"Fc media hipotética: {rows[0]['escenario_central']['fuerza_tangencial_media_N']:.1f} N; nueve estaciones")


if __name__ == "__main__":
    main()
