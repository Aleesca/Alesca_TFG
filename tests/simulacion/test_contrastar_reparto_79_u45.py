"""Comportamiento del contraste de traslados unitarios."""

import contrastar_reparto_79_u45 as contraste
import reparto_u45 as diseno


def test_enumera_todos_los_traslados_sin_alterar_los_puestos_fijos():
    casos = contraste.enumerar()
    base = casos["referencia"]
    assert base == diseno.DOTACION
    assert len(casos) == 31
    movimientos = set()
    for nombre, reparto in casos.items():
        assert sum(reparto.values()) == 79
        assert reparto["recepcion_comun"] == base["recepcion_comun"]
        assert reparto["lavado_culata"] == base["lavado_culata"]
        if nombre == "referencia":
            continue
        cambios = {g: reparto[g] - base[g] for g in base if reparto[g] != base[g]}
        origen = [g for g, diferencia in cambios.items() if diferencia == -1]
        destino = [g for g, diferencia in cambios.items() if diferencia == 1]
        assert len(cambios) == 2 and len(origen) == len(destino) == 1
        assert origen[0] in contraste.GRUPOS and destino[0] in contraste.GRUPOS
        movimientos.add((origen[0], destino[0]))
    assert len(movimientos) == 30


def _caso(replicas, alcanza_reserva):
    return {
        "replicas": [
            {
                "semilla": semilla,
                "por_familia": {
                    familia: {"caudal_pz_h": caudal}
                    for familia, caudal in familias.items()
                },
            }
            for semilla, familias in replicas
        ],
        "sostiene_admision": alcanza_reserva,
        "alcanza_reserva": alcanza_reserva,
    }


def test_ordena_por_peor_familia_y_semilla_no_por_media():
    resultados = {
        "referencia": _caso(
            [(1, {"CUL": 50, "TAP": 51}), (2, {"CUL": 52, "TAP": 53})], True
        ),
        "media_alta": _caso(
            [(1, {"CUL": 100, "TAP": 100}), (2, {"CUL": 100, "TAP": 49})], False
        ),
        "mejor_minimo": _caso(
            [(1, {"CUL": 51, "TAP": 52}), (2, {"CUL": 53, "TAP": 54})], True
        ),
    }
    filas = contraste.ordenar(resultados)
    assert [fila["caso"] for fila in filas] == [
        "mejor_minimo",
        "referencia",
        "media_alta",
    ]
    for fila, esperado in zip(
        filas,
        [(51, "CUL", 1, 1, True), (50, "CUL", 1, 0, True), (49, "TAP", 2, -1, False)],
        strict=True,
    ):
        assert (
            fila["peor_caudal_pz_h"],
            fila["familia_limitante"],
            fila["semilla_limitante"],
            fila["diferencia_peor_caudal_vs_referencia_pz_h"],
            fila["alcanza_reserva"],
        ) == esperado
