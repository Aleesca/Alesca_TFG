import hashlib
from pathlib import Path

import almacen_datos as datos


def test_sombras_corresponden_a_los_step_y_orden_de_mecanizado():
    resultado = datos.load("data/fabricacion/resultados/sombras-hombros-estados.json")
    contenido = Path(resultado["script"]).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(contenido).hexdigest() == resultado["sha256_script_lf"]
    for index, estado in enumerate(resultado["estados"]):
        assert hashlib.sha256(Path(estado["archivo"]).read_bytes()).hexdigest() == estado["sha256"]
        retirados = {1, 4, 2, 3} if index == 5 else set([1, 4, 2, 3][:index])
        assert len(estado["mediciones"]) == 8
        for medida in estado["mediciones"]:
            assert abs(medida["sombra_mm3"] - 222.011449) < 0.000002
            esperado = 0 if medida["munequilla"] in retirados else medida["sombra_mm3"]
            assert abs(medida["interseccion_mm3"] - esperado) < 0.000002


def test_ascenso_actual_identifica_poses_y_residuo_muestreado():
    resultado = datos.load("data/fabricacion/resultados/ascenso-hombros-ciguenal.json")
    script = Path(resultado["script"]).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(script).hexdigest() == resultado["sha256_script_lf"]
    for fuente in [resultado["herramienta"], *resultado["muestras"]]:
        assert hashlib.sha256(Path(fuente["archivo"]).read_bytes()).hexdigest() == fuente["sha256"]
    for muestra in resultado["muestras"]:
        for lado in (-1, 1):
            poses = {p["angulo_grados"]: p for p in muestra["poses"] if p["lado"] == lado}
            assert poses[16.512]["plaquita_mm3"] == 0
            assert poses[32.7438]["plaquita_mm3"] == 0.004563
            assert all(p["portaherramientas_mm3"] == 0 for p in poses.values())
    muestreo = resultado["sustraccion_discreta_M1"]
    assert muestreo["sombra_inicial_mm3"] == 222.011449
    assert muestreo["acumulado"][-1]["sombra_restante_mm3"] == 218.186188
