"""Comprueba la conciliación del catálogo con las rutas y los lotes físicos."""

import math
from collections import Counter, defaultdict

import pytest

import almacen_datos as datos
import catalogar_fases_atencion as fases_atencion
from catalogar_fases_atencion import (
    ABS_TOL_S,
    DESTINO,
    calcular,
    leer_catalogo,
    validar,
)
from simulacion_determinista.simulacion_determinista import construir_referencia


def test_leer_catalogo_atiende_al_contenido_ante_una_huella_distinta(monkeypatch):
    original = datos.load(DESTINO)
    ruta = next(iter(original["fuentes_sha256"]))
    digest = datos.digest
    monkeypatch.setattr(datos, "digest", lambda p: "0" * 64 if p == ruta else digest(p))

    assert leer_catalogo() == original

    cambiado = calcular()
    cambiado["operaciones"][0]["recurso"] = "cambio técnico"
    monkeypatch.setattr(fases_atencion, "calcular", lambda: cambiado)
    with pytest.raises(ValueError, match="cambió su contenido"):
        leer_catalogo()


def test_catalogo_concilia_con_ciclos_y_preparaciones_del_motor():
    catalogo = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), catalogo)
    referencia = construir_referencia()
    fases = defaultdict(list)
    operaciones = [op for op in catalogo["operaciones"] if op["escenario"] != "E0"]
    assert Counter(op["familia"] for op in operaciones) == {
        "CUL": 10,
        "TAP": 5,
        "CIG": 14,
    }
    for op in operaciones:
        fases[op["suboperacion_motor"]].extend(op["fases"])
    residuos = {
        op["suboperacion_motor"]: op.get("residuo_redondeo_s", 0) for op in operaciones
    }
    grupos = catalogo["preparaciones"]
    assert Counter(grupo["familia"] for grupo in grupos) == {
        "CUL": 7,
        "TAP": 5,
        "CIG": 12,
    }
    for familia, ruta in referencia["rutas"].items():
        for paso in ruta:
            for sub in paso.suboperaciones:
                total = math.fsum(tramo["duracion_s"] for tramo in fases[sub.id])
                assert math.isclose(
                    total + residuos[sub.id],
                    sub.proceso_s,
                    rel_tol=0,
                    abs_tol=ABS_TOL_S,
                )
        tiempo_catalogo = math.fsum(
            grupo["preparacion_s_lote"] / grupo["piezas_base"]
            for grupo in grupos
            if grupo["familia"] == familia
        )
        tiempo_motor = math.fsum(
            sub.preparacion_s / sub.lote_preparacion
            for paso in ruta
            for sub in paso.suboperaciones
        )
        assert math.isclose(tiempo_catalogo, tiempo_motor, rel_tol=0, abs_tol=ABS_TOL_S)

    for sub in ("CUL-01.2+CUL-01.3+CUL-01.4", "CUL-01.5G+CUL-01.5C"):
        ultima = max(fases[sub], key=lambda tramo: tramo["orden_en_suboperacion"])
        assert ultima["nombre"] == "desamarre_y_descarga"


def test_los_dos_escenarios_tap01_conservan_su_propio_ciclo_y_atencion():
    catalogo = calcular()
    tap01 = {
        op["escenario"]: op
        for op in catalogo["operaciones"]
        if op["operacion"] == "TAP-01"
    }
    assert catalogo["escenario_activo_tap01"] == "E1"
    assert (
        catalogo["escenario_antecedente_tap01"]["estado"] == "antecedente_historico_sin_atc"
    )
    assert set(tap01) == {"E0", "E1"}
    for escenario, ciclo, manual in (
        ("E0", 442.0718052737101, 324),
        ("E1", 310.0718052737101, 144),
    ):
        op = tap01[escenario]
        assert op["ciclo_objetivo_s"] == pytest.approx(ciclo, rel=0, abs=ABS_TOL_S)
        assert op["atencion_publicada_s_pieza"] == manual
        assert op["residuo_redondeo_s"] > ABS_TOL_S
    assert [
        tramo["duracion_s"]
        for tramo in tap01["E1"]["fases"]
        if tramo["nombre"].startswith("ATC_")
    ] == [12] * 4

    tap01["E1"]["fases"][0]["duracion_s"] += 0.01
    with pytest.raises(ValueError, match="no concilian el ciclo"):
        validar(catalogo)


def test_laboratorio_distingue_equipo_conocido_y_atencion_efectiva():
    catalogo = calcular()
    laboratorio = catalogo["laboratorio_compartido"]
    assert Counter(a["familia"] for a in laboratorio["auditorias"]) == {
        "CUL": 2,
        "TAP": 2,
        "CIG": 2,
    }
    assert laboratorio["subtotal_cuantificado_equipo_h_anuales"] == pytest.approx(
        1517.305
    )
    assert laboratorio["carga_conjunta_equipo_h_anuales"] is None
    cuantificadas = [
        a for a in laboratorio["auditorias"] if a["carga_equipo_h_anuales"] is not None
    ]
    assert {a["familia"] for a in cuantificadas} == {"TAP"}
    assert [a["ocupacion_equivalente_s_pieza"] for a in cuantificadas] == [15, 3]
    assert all(
        a["atencion_efectiva_s_persona_muestra"] is None
        for a in laboratorio["auditorias"]
    )

    cuantificadas[0]["estado_imputacion"] = "pendiente_de_reparto"
    with pytest.raises(ValueError, match="duplicaría un ciclo"):
        validar(catalogo)
