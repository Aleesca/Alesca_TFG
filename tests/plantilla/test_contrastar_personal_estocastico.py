"""Pruebas del contraste estocástico de perfiles de personal y su productor SQLite."""

from __future__ import annotations

import math

import pytest

import almacen_datos as datos
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import DESTINO as CONTRASTE_DET
from contrastar_personal_estocastico import (
    DESTINO,
    DESTINO_LARGO,
    FUENTES_SHA256,
    FUENTES_SHA256_LARGO,
    construir_perfiles,
    construir_perfiles_u45_com,
)
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    FRACCION_PRECISION,
    PIEZAS_POR_FAMILIA,
    PILOTO,
    PerfilPersonal,
    caso_referencia,
    correr_perfiles,
    lanzar,
    lanzar_rango,
    politica_de,
    tiempo_flujo_medio,
)
from simulacion_estocastica.escenarios import MAX_REPLICAS, FalloExplicito
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.motor import validar_personal
from simulacion_estocastica.personal_planta import FaseAtencion
from simulacion_estocastica.resultados import fines_de


def _verificar_identidad_estancia_resultado(
    resultado, familias: tuple[str, ...], piezas: int, intervalo_s: float
) -> None:
    espera = dict.fromkeys(familias, 0.0)
    averia = dict.fromkeys(familias, 0.0)
    for familia, identificador in resultado.base.intervalos:
        clave = (familia, identificador)
        espera[familia] += resultado.espera_personal_pieza_s.get(clave, 0.0)
        averia[familia] += resultado.averia_pieza_s.get(clave, 0.0)
    for familia in familias:
        estancia = tiempo_flujo_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            piezas,
        )
        reconstruida = (
            resultado.sobre_recurso_s[familia]
            + espera[familia] / piezas
            + averia[familia] / piezas
            + resultado.base.espera_media_s[familia]
        )
        assert estancia == pytest.approx(reconstruida, rel=0.0, abs=1e-6)


# ---------------------------------------------------------------------------
# 1. Verificación del documento publicado en SQLite
# ---------------------------------------------------------------------------


def test_documento_publicado_en_sqlite_cumple_esquema_e_invariantes():
    assert list((datos.ROOT / "data").rglob("*.json")) == []

    doc = datos.load(DESTINO)
    assert doc["estado"] == "contraste_estocastico_personal_de_estudio"
    for clave in (
        "alcance",
        "programa",
        "decisiones_modelado",
        "diseno_s2",
        "fallo_s3",
        "perfiles",
        "fuentes_sha256",
    ):
        assert clave in doc

    assert {
        datos.physical_path(datos.ROOT / r).relative_to(datos.ROOT).as_posix()
        for r in doc["fuentes_sha256"]
    } == set(FUENTES_SHA256)
    for digest_hex in doc["fuentes_sha256"].values():
        assert len(digest_hex) == 64

    programa = doc["programa"]
    assert programa["entradas_por_familia"] == PIEZAS_POR_FAMILIA
    assert programa["corte_ultima_entrada_s"] == pytest.approx(
        (PIEZAS_POR_FAMILIA - 1) * programa["intervalo_s"]
    )

    diseno = doc["diseno_s2"]
    assert diseno["piloto"] == PILOTO
    assert diseno["max_replicas"] == MAX_REPLICAS
    assert diseno["fraccion_precision"] == FRACCION_PRECISION
    assert PILOTO <= diseno["replicas_comunes"] <= MAX_REPLICAS
    assert diseno["precision_alcanzada_global"] is True

    fallo_s3 = doc["fallo_s3"]
    assert fallo_s3["recurso"] == "centro_culata"
    assert fallo_s3["unidad"] == 0
    assert fallo_s3["inicio_s"] == pytest.approx(3854.874, rel=0.0, abs=1e-3)
    assert fallo_s3["reparacion_s"] == pytest.approx(2684.874, rel=0.0, abs=1e-3)

    contraste_det = datos.load(CONTRASTE_DET)
    fin_det = contraste_det["escenarios"]["H-RES-01"]["fin_s"]

    puestos_esperados = {
        "ilimitado": None,
        "H-RES-01": 116,
        "dedicado_86": 86,
        "polivalente_72": 72,
    }
    perfiles_esperados = tuple(puestos_esperados)
    assert tuple(doc["perfiles"]) == perfiles_esperados

    familias = ("CUL", "TAP", "CIG")
    for nombre in perfiles_esperados:
        perfil = doc["perfiles"][nombre]
        assert perfil["puestos"] == puestos_esperados[nombre]
        if puestos_esperados[nombre] is None:
            assert perfil["dotacion"] is None
        else:
            assert sum(perfil["dotacion"].values()) == puestos_esperados[nombre]
        assert set(perfil["escenarios"]) == {"R0", "S1", "S2", "S3"}

        for escenario in ("R0", "S3"):
            res = perfil["escenarios"][escenario]
            assert res["terminadas"] == dict.fromkeys(familias, PIEZAS_POR_FAMILIA)
            assert res["en_curso"] == 0
            for familia in familias:
                componentes = (
                    res["sobre_recurso_medio_s_pieza"][familia]
                    + res["espera_personal_media_s_pieza"][familia]
                    + res["averia_media_s_pieza"][familia]
                    + res["espera_fuera_de_recurso_media_s_pieza"][familia]
                )
                assert res["estancia_media_s_pieza"][familia] == pytest.approx(
                    componentes, rel=0.0, abs=1e-6
                )

        r0 = perfil["escenarios"]["R0"]
        assert r0["makespan_s"] == pytest.approx(fin_det, rel=0.0, abs=1e-5)
        assert r0["espera_personal_por_peticion_total_s"] == 0.0

        s3 = perfil["escenarios"]["S3"]
        assert s3["fallos"] == 1
        assert set(s3["recuperacion"]) == set(familias)

        for escenario in ("S1", "S2"):
            estoc = perfil["escenarios"][escenario]
            assert estoc["replicas"] == diseno["replicas_comunes"]
            for familia in familias:
                componentes = (
                    estoc["sobre_recurso_medio_s_pieza"][familia]["media"]
                    + estoc["espera_personal_media_s_pieza"][familia]["media"]
                    + estoc["averia_media_s_pieza"][familia]["media"]
                    + estoc["espera_fuera_de_recurso_media_s_pieza"][familia]["media"]
                )
                assert estoc["estancia_media_s_pieza"][familia][
                    "media"
                ] == pytest.approx(componentes, rel=0.0, abs=1e-6)

    semiamplitudes = [
        doc["perfiles"][nombre]["escenarios"]["S2"]["estancia_media_s_pieza"][familia][
            "semiamplitud_relativa"
        ]
        for nombre in perfiles_esperados
        for familia in familias
    ]
    assert diseno["semiamplitud_relativa_max_s2"] == pytest.approx(
        max(semiamplitudes), rel=0.0, abs=1e-12
    )
    assert diseno["semiamplitud_relativa_max_s2"] <= FRACCION_PRECISION
    for nombre in perfiles_esperados:
        for familia in familias:
            celda = doc["perfiles"][nombre]["escenarios"]["S2"][
                "estancia_media_s_pieza"
            ][familia]
            assert celda["precision_5pct_alcanzada"] is True
            assert celda["semiamplitud_relativa"] <= FRACCION_PRECISION

    # Equivalencia exacta H-RES-01 == ilimitado en los 4 escenarios.
    ilim_esc = doc["perfiles"]["ilimitado"]["escenarios"]
    hres_esc = doc["perfiles"]["H-RES-01"]["escenarios"]
    for escenario in ("R0", "S3"):
        assert hres_esc[escenario]["espera_personal_por_peticion_total_s"] == 0.0
        assert hres_esc[escenario]["delta_makespan_vs_ilimitado_s"] == pytest.approx(
            0.0, abs=1e-5
        )
        assert hres_esc[escenario]["makespan_s"] == pytest.approx(
            ilim_esc[escenario]["makespan_s"], rel=0.0, abs=1e-5
        )
        for familia in familias:
            assert hres_esc[escenario]["delta_estancia_vs_ilimitado_s_pieza"][
                familia
            ] == pytest.approx(0.0, abs=1e-5)
            assert hres_esc[escenario]["estancia_media_s_pieza"][
                familia
            ] == pytest.approx(
                ilim_esc[escenario]["estancia_media_s_pieza"][familia],
                rel=0.0,
                abs=1e-5,
            )

    for escenario in ("S1", "S2"):
        assert hres_esc[escenario]["espera_personal_por_peticion_total_s"][
            "media"
        ] == pytest.approx(0.0, abs=1e-9)
        assert hres_esc[escenario]["delta_makespan_vs_ilimitado_s"][
            "media"
        ] == pytest.approx(0.0, abs=1e-5)
        assert hres_esc[escenario]["delta_makespan_vs_ilimitado_s"][
            "desviacion"
        ] == pytest.approx(0.0, abs=1e-5)
        for familia in familias:
            delta_fam = hres_esc[escenario]["delta_estancia_vs_ilimitado_s_pieza"][
                familia
            ]
            assert delta_fam["media"] == pytest.approx(0.0, abs=1e-5)
            assert delta_fam["desviacion"] == pytest.approx(0.0, abs=1e-5)


# ---------------------------------------------------------------------------
# 2. Equivalencia bit a bit de lanzar_rango y validación de rangos
# ---------------------------------------------------------------------------


@pytest.mark.slow
def test_lanzar_rango_equivale_bit_a_bit_a_lanzar_y_valida_rangos():
    caso = caso_referencia()
    politica = politica_de(caso, "S2")

    esperado = lanzar(caso, politica, 2)
    parte_0 = lanzar_rango(caso, politica, 0, 1)
    parte_1 = lanzar_rango(caso, politica, 1, 2)
    obtenido = parte_0 + parte_1

    assert len(obtenido) == len(esperado) == 2
    for rep_obt, rep_esp in zip(obtenido, esperado, strict=True):
        assert rep_obt == rep_esp

    for desde, hasta in (
        (-1, 1),
        (0, 0),
        (2, 1),
        (True, 2),
        (0, False),
        (0, 1.5),
        (0, MAX_REPLICAS + 1),
    ):
        with pytest.raises(ValueError):
            lanzar_rango(caso, politica, desde, hasta)

    # También con personal y llegadas sintéticas.
    rutas = {
        "CUL": (
            det.Paso(
                "m",
                1,
                (det.Suboperacion("op", 10.0, 0.0, 1, "m:g"),),
            ),
        )
    }
    caso_sint = {"rutas": rutas, "parque": {"m": 2}, "carga_modelo_s": {"m": 10.0}}
    llegadas_sint = [det.Llegadas("CUL", 4, 2.0)]
    fases_sint = {
        "op": (
            FaseAtencion(6.0, True, "manual"),
            FaseAtencion(4.0, False, "auto"),
        )
    }
    directo = ejecutar(
        rutas,
        {"m": 2},
        llegadas_sint,
        politica=politica,
        replicas=2,
        dotacion={"g": 1},
        fases=fases_sint,
        grupo_por_recurso={"m": "g"},
    )
    por_rango = lanzar_rango(
        caso_sint,
        politica,
        0,
        1,
        dotacion={"g": 1},
        fases=fases_sint,
        grupo_por_recurso={"m": "g"},
        llegadas=llegadas_sint,
    ) + lanzar_rango(
        caso_sint,
        politica,
        1,
        2,
        dotacion={"g": 1},
        fases=fases_sint,
        grupo_por_recurso={"m": "g"},
        llegadas=llegadas_sint,
    )
    assert por_rango == directo


# ---------------------------------------------------------------------------
# 3. Smoke test de correr_perfiles y verificación puntual de planta
# ---------------------------------------------------------------------------


@pytest.mark.slow
def test_correr_perfiles_smoke_sintetico_converge_secuencialmente():
    rutas = {
        "CUL": (
            det.Paso(
                "a",
                1,
                (det.Suboperacion("s_a", 8.0, 0.0, 1, "a:g"),),
            ),
            det.Paso(
                "b",
                1,
                (det.Suboperacion("s_b", 5.0, 0.0, 1, "b:g"),),
            ),
        ),
        "TAP": (
            det.Paso(
                "b",
                1,
                (det.Suboperacion("s_t", 3.0, 0.0, 1, "b:g"),),
            ),
        ),
    }
    caso = {
        "rutas": rutas,
        "parque": {"a": 1, "b": 1},
        "carga_modelo_s": {"a": 8.0, "b": 8.0},
    }
    llegadas = [
        det.Llegadas("CUL", 10, 14.0),
        det.Llegadas("TAP", 10, 14.0),
    ]
    fases = {
        "s_a": (
            FaseAtencion(4.0, True, "carga"),
            FaseAtencion(4.0, False, "maquinado"),
        ),
        "s_b": (
            FaseAtencion(3.0, True, "carga"),
            FaseAtencion(2.0, False, "maquinado"),
        ),
        "s_t": (FaseAtencion(3.0, True, "atencion"),),
    }
    perfiles = (
        PerfilPersonal(
            nombre="ilimitado",
            puestos=None,
            dotacion=None,
            fases=None,
            regla_fases="sin_restriccion",
        ),
        PerfilPersonal(
            nombre="compartido_1",
            puestos=1,
            dotacion={"g": 1},
            fases=fases,
            grupo_por_recurso={"a": "g", "b": "g"},
            regla_fases="pool_compartido",
        ),
    )
    fallo = FalloExplicito("a", 0, 10.0, 6.0)
    campana = correr_perfiles(
        caso,
        perfiles,
        cerrar_precision=True,
        comprobar_muestra=True,
        llegadas=llegadas,
        fallo_s3=fallo,
    )

    n = campana["replicas_comunes"]
    assert PILOTO < n < MAX_REPLICAS
    assert campana["precision_alcanzada_global"] is True
    assert campana["semiamplitud_relativa_max_s2"] <= FRACCION_PRECISION
    assert campana["fallo_s3"] == fallo

    res_ilim = campana["resultados"]["ilimitado"]
    res_comp = campana["resultados"]["compartido_1"]
    assert len(res_comp["S1"]) == len(res_comp["S2"]) == n
    assert len(res_ilim["S1"]) == len(res_ilim["S2"]) == n

    # R0 sin personal y con personal: traza válida, identidad y conservación.
    for res in (res_comp["R0"], res_comp["S3"], res_comp["S1"][0], res_comp["S2"][0]):
        assert res.traza_personal
        comprobar_traza(res.traza_personal)
    for rep in (*res_comp["S1"][1:], *res_comp["S2"][1:]):
        assert rep.traza_personal == ()
    assert math.fsum(res_comp["R0"].espera_personal_s.values()) > 0.0
    assert math.fsum(res_comp["S3"].espera_personal_s.values()) > 0.0
    for escenario in ("R0", "S3"):
        _verificar_identidad_estancia_resultado(
            res_ilim[escenario], ("CUL", "TAP"), 10, 14.0
        )
        _verificar_identidad_estancia_resultado(
            res_comp[escenario], ("CUL", "TAP"), 10, 14.0
        )
    for rep in (*res_comp["S1"], *res_comp["S2"]):
        assert rep.base.terminadas == {"CUL": 10, "TAP": 10, "CIG": 0}
        assert rep.base.en_curso == 0
        _verificar_identidad_estancia_resultado(rep, ("CUL", "TAP"), 10, 14.0)

    # Modo sin cierre secuencial: se queda en PILOTO.
    solo_piloto = correr_perfiles(
        caso,
        perfiles,
        cerrar_precision=False,
        comprobar_muestra=False,
        llegadas=llegadas,
        fallo_s3=fallo,
    )
    assert solo_piloto["replicas_comunes"] == PILOTO

    # Validaciones de entrada en correr_perfiles.
    with pytest.raises(ValueError):
        correr_perfiles(caso, (), llegadas=llegadas, fallo_s3=fallo)
    with pytest.raises(ValueError):
        correr_perfiles(
            caso, (perfiles[0], perfiles[0]), llegadas=llegadas, fallo_s3=fallo
        )
    with pytest.raises(ValueError):
        correr_perfiles(caso, perfiles, llegadas=[], fallo_s3=fallo)
    with pytest.raises(ValueError):
        correr_perfiles(
            caso,
            perfiles,
            llegadas=[llegadas[0], llegadas[0]],
            fallo_s3=fallo,
        )
    with pytest.raises(ValueError):
        correr_perfiles(
            caso,
            perfiles,
            llegadas=[det.Llegadas("CUL", 10, 14.0, inicio_s=5.0)],
            fallo_s3=fallo,
        )


@pytest.mark.slow
def test_planta_r0_y_s3_puntuales_dedicado_86_y_polivalente_72():
    caso = caso_referencia()
    catalogo = leer_catalogo()
    contraste_det = datos.load(CONTRASTE_DET)
    doc = datos.load(DESTINO)
    perfiles = {p.nombre: p for p in construir_perfiles(caso, catalogo, contraste_det)}
    familias = det.FAMILIAS
    esperadas = dict.fromkeys(familias, PIEZAS_POR_FAMILIA)
    pol_r0 = politica_de(caso, "R0")
    pol_s3 = politica_de(caso, "S3")

    for nombre in ("dedicado_86", "polivalente_72"):
        perfil = perfiles[nombre]
        r0 = lanzar_rango(
            caso,
            pol_r0,
            0,
            1,
            comprobar=False,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
        )[0]
        s3 = lanzar_rango(
            caso,
            pol_s3,
            0,
            1,
            comprobar=(nombre == "polivalente_72"),
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
        )[0]

        for res in (r0, s3):
            assert res.base.terminadas == esperadas
            assert res.base.en_curso == 0
            assert res.traza_personal
            comprobar_traza(res.traza_personal)
            _verificar_identidad_estancia_resultado(
                res, familias, PIEZAS_POR_FAMILIA, caso["intervalo_s"]
            )

        pub_r0 = doc["perfiles"][nombre]["escenarios"]["R0"]
        pub_s3 = doc["perfiles"][nombre]["escenarios"]["S3"]
        assert r0.base.makespan_s == pytest.approx(
            pub_r0["makespan_s"], rel=0.0, abs=1e-6
        )
        assert math.fsum(r0.espera_personal_s.values()) == 0.0
        assert s3.fallos == 1
        assert s3.reparacion_s == pytest.approx(
            caso["carga_modelo_s"]["centro_culata"], rel=0.0, abs=1e-6
        )
        assert s3.base.makespan_s == pytest.approx(
            pub_s3["makespan_s"], rel=0.0, abs=1e-6
        )
        espera_s3 = math.fsum(s3.espera_personal_s.values())
        if nombre == "polivalente_72":
            assert espera_s3 > 0.0
        assert espera_s3 == pytest.approx(
            pub_s3["espera_personal_por_peticion_total_s"], rel=0.0, abs=1e-6
        )
        assert (
            sum(s3.peticiones_demoradas.values())
            == pub_s3["peticiones_demoradas_total"]
        )
        for familia in familias:
            est_r0 = tiempo_flujo_medio(
                fines_de(r0.base.intervalos, familia),
                caso["intervalo_s"],
                PIEZAS_POR_FAMILIA,
            )
            est_s3 = tiempo_flujo_medio(
                fines_de(s3.base.intervalos, familia),
                caso["intervalo_s"],
                PIEZAS_POR_FAMILIA,
            )
            assert est_r0 == pytest.approx(
                pub_r0["estancia_media_s_pieza"][familia], rel=0.0, abs=1e-6
            )
            assert est_s3 == pytest.approx(
                pub_s3["estancia_media_s_pieza"][familia], rel=0.0, abs=1e-6
            )


def test_perfiles_u45_com_validan_contra_parque_comercial():
    caso = caso_referencia()
    catalogo = leer_catalogo()
    contraste_det = datos.load(CONTRASTE_DET)
    rutas_com, parque_u45, perfiles = construir_perfiles_u45_com(
        caso, catalogo, contraste_det
    )
    assert sum(parque_u45.values()) == 116
    assert tuple(p.nombre for p in perfiles) == (
        "ilimitado",
        "H-RES-01",
        "dedicado_86",
        "polivalente_72",
    )
    for perfil in perfiles:
        if perfil.dotacion is not None:
            validar_personal(
                rutas_com,
                parque_u45,
                perfil.dotacion,
                perfil.fases,
                perfil.grupo_por_recurso,
            )


def test_documento_largo_personal_publicado_en_sqlite():
    doc = datos.load(DESTINO_LARGO)
    assert doc["estado"] == "contraste_estocastico_personal_campana_larga_18000"
    assert doc["parque_nombre"] == "U45_COM"
    assert doc["total_puestos"] == 116
    assert doc["antecedente_campana_corta"] == DESTINO
    assert doc["programa"]["piezas_por_familia"] == 18_000
    assert doc["programa"]["limite_eventos_defecto_previo"] == 2_000_000
    assert doc["programa"]["limite_eventos_campana_larga_personal"] == 5_000_000

    assert {
        datos.physical_path(datos.ROOT / r).relative_to(datos.ROOT).as_posix()
        for r in doc["huellas_sha256"]
    } == set(FUENTES_SHA256_LARGO)
    for digest_hex in doc["huellas_sha256"].values():
        assert len(digest_hex) == 64

    verif = doc["verificacion_h_res_01_vs_ilimitado"]
    assert verif["R0_nominal"]["equivalente_a_ilimitado"] is True
    assert verif["A996_base"]["equivalente_a_ilimitado"] is True

    escs = doc["escenarios"]
    assert set(escs) == {"R0_nominal", "A996_base", "A980_ZF"}
    assert escs["R0_nominal"]["dedicado_86"]["coste_computo"]["eventos_procesados_max"] > 2_000_000
    for esc_id in ("A996_base", "A980_ZF"):
        for nombre in ("ilimitado", "dedicado_86", "polivalente_72"):
            bloque = escs[esc_id][nombre]
            assert bloque["replicas"] == 12
            assert bloque["telemetria"]["tope_fallos_alcanzado_en_alguna_replica"] is False
            assert bloque["coste_computo"]["eventos_procesados_max"] < 5_000_000
