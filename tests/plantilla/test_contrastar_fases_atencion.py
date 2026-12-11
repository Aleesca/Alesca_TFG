"""Verifica la ventana publicada y la contabilidad de la espera de personal."""

import sys

import pytest

import almacen_datos as datos
import contrastar_fases_atencion as mod
from contrastar_fases_atencion import DESTINO, calcular


def test_main_reutiliza_el_contraste_ante_un_cambio_de_prosa(store, monkeypatch):
    repo, _ = store
    datos.import_repository()
    codigo = repo / "modelo.py"
    codigo.write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(mod, "CODIGO_CONTRASTE", (codigo,))
    monkeypatch.setattr(mod, "DESTINO", repo / DESTINO)
    monkeypatch.setattr(sys, "argv", ["contrastar_fases_atencion.py"])
    caso = {"rutas": {}, "parque": {"m": 1}, "intervalo_s": 3}
    fases = {"actividad": (mod.FaseAtencion(1, True, "original"),)}
    monkeypatch.setattr(mod, "_preparar_entradas", lambda: (caso, fases, "E1", ({}, {})))
    ejecuciones = []

    def calcular_prueba(caso, fases, escenario, reservas):
        ejecuciones.append(fases["actividad"][0].duracion_s)
        resumen = {
            "puestos": 1,
            "fin_s": ejecuciones[-1],
            "espera_personal_por_peticion_total_s": 0,
        }
        return {"escenarios": {"H-RES-01": resumen}}

    monkeypatch.setattr(mod, "_calcular", calcular_prueba)
    mod.main()
    fases["actividad"] = (mod.FaseAtencion(1, True, "texto editado"),)
    mod.main()
    assert ejecuciones == [1]

    fases["actividad"] = (mod.FaseAtencion(2, True, "texto editado"),)
    mod.main()
    assert ejecuciones == [1, 2]
    monkeypatch.setattr(sys, "argv", ["contrastar_fases_atencion.py", "--forzar"])
    mod.main()
    assert ejecuciones == [1, 2, 2]


def test_main_no_sustituye_el_resultado_de_entradas_mas_recientes(store, monkeypatch):
    repo, _ = store
    datos.import_repository()
    codigo = repo / "modelo.py"
    codigo.write_text("x = 1\n", encoding="utf-8")
    destino = repo / DESTINO
    fuente = repo / "data/cadencia.json"
    monkeypatch.setattr(mod, "CODIGO_CONTRASTE", (codigo,))
    monkeypatch.setattr(mod, "DESTINO", destino)
    monkeypatch.setattr(sys, "argv", ["contrastar_fases_atencion.py"])

    def preparar():
        caso = {"rutas": {}, "parque": {}, "intervalo_s": datos.load(fuente)["intervalo_s"]}
        return caso, {}, "E1", ({}, {})

    def calcular_prueba(caso, *_):
        datos.save(fuente, {"intervalo_s": 5})
        clave_actual = mod._clave_contraste(*preparar())
        datos.save(destino, {"valor": 5}, calculo=clave_actual)
        return {"valor": caso["intervalo_s"]}

    monkeypatch.setattr(mod, "_preparar_entradas", preparar)
    monkeypatch.setattr(mod, "_calcular", calcular_prueba)
    datos.save(fuente, {"intervalo_s": 3})
    with pytest.raises(RuntimeError, match="Las entradas cambiaron durante el cálculo"):
        mod.main()
    assert datos.cargar_calculo(destino, mod._clave_contraste(*preparar())) == {"valor": 5}


@pytest.mark.slow
def test_contraste_publicado_reproduce_la_ventana():
    resultado = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), resultado)
    escenarios = resultado["escenarios"]
    referencia = escenarios["H-RES-01"]
    assert referencia["puestos"] == 116
    assert referencia["fin_s"] == pytest.approx(44059.850034, rel=0, abs=1e-6)
    for nombre, puestos in (
        ("fases_grupos_dedicados", 86),
        ("sensibilidad_polivalencia_por_familia", 72),
        ("sensibilidad_una_persona_menos_en_centro_culata", 85),
    ):
        escenario = escenarios[nombre]
        assert escenario["puestos"] == puestos
        assert escenario["terminadas"] == {"CUL": 540, "TAP": 540, "CIG": 540}
        assert escenario["en_curso_final"] == 0
        assert escenario["terminadas_al_corte"] == {"CUL": 477, "TAP": 523, "CIG": 413}
        assert escenario["fin_s"] == pytest.approx(referencia["fin_s"], rel=0, abs=1e-6)
        for familia in referencia["terminadas"]:
            componentes = (
                escenario["sobre_recurso_sin_espera_personal_medio_s_pieza"][familia]
                + escenario["espera_personal_media_s_pieza"][familia]
                + escenario["espera_fuera_de_recurso_media_s_pieza"][familia]
            )
            assert escenario["estancia_media_s_pieza"][familia] == pytest.approx(
                componentes
            )
    assert (
        escenarios["fases_grupos_dedicados"]["espera_personal_por_peticion_total_s"]
        == 0
    )
    polivalencia = escenarios["sensibilidad_polivalencia_por_familia"]
    assert polivalencia["dotacion"] == {
        "recepcion_comun": 7,
        "CUL": 37,
        "TAP": 12,
        "CIG": 16,
    }
    assert polivalencia["espera_personal_por_peticion_total_s"] == 0
    reducido = escenarios["sensibilidad_una_persona_menos_en_centro_culata"]
    assert reducido["espera_personal_por_peticion_total_s"] == pytest.approx(556.197505)
    assert reducido["peticiones_demoradas"] == 125
    assert reducido["espera_personal_media_s_pieza"]["CUL"] > 0
