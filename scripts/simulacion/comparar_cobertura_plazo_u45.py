"""Compara cobertura continua con semillas comunes en el plazo anual U-45."""

from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/comparacion-cobertura-plazo-u45.json"
SEMILLA = 20263001


def simular(caso):
    continua, bajas = caso
    _, resultado = plazo.simular(
        (1.0, SEMILLA, bajas, False), cobertura_continua=continua
    )
    resultado.update(plazo.comprobar_espacio(resultado["espera_alm_ent_max"], plazo.espacio()))
    return f"continua_{int(continua)}_bajas_{int(bajas)}", resultado


def main():
    casos = [(c, b) for c in (False, True) for b in (False, True)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        resultados = dict(pool.map(simular, casos))
    informe = {
        "cadencia_pz_h": diseno.CADENCIA,
        "dotacion": diseno.DOTACION,
        "semilla": SEMILLA,
        "reparto_mecanico": 1.0,
        "escenario_bajas": plazo.ESCENARIO,
        "casos": resultados,
    }
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    assert datos.load(DESTINO) == informe
    print(f"Registrado {DESTINO}", flush=True)


if __name__ == "__main__":
    main()
