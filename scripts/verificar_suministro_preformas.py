"""Deriva reservas y controles nominales de recepción, sin declarar lotes conformes."""

import hashlib
import json
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
SPEC = "Data/fabricacion/suministro-preformas.json"
OUT = "Data/definicion-piezas/resultados/suministro-preformas.json"


def main():
    hashes = {}

    def read(path):
        hashes[path] = _datos_sqlite.digest(ROOT / path)
        return _datos_sqlite.load(ROOT / path)

    spec = read(SPEC)
    study = read(spec["datos_geometria"])
    read(spec["fuentes"])
    geometry = read("Data/definicion-piezas/resultados/radios-culata-fusion.json")
    old = read("Data/definicion-piezas/resultados/estudio-fabricacion-calculos.json")
    assert geometry["preforma_contiene_revision"]
    assert all(r["criterio_nominal_035_satisfecho"] for r in geometry["interfaces"])
    controls = []
    u = spec["recepcion_comun"]["U_dimension_max_mm"]
    for item in study["presupuestos_mm"]:
        variations = item["variacion_desfavorable"]
        incoming = {
            k: v
            for k, v in variations.items()
            if k in {"suministro", "prenucleo", "descentrado"}
        }
        process = {k: v for k, v in variations.items() if k not in incoming}
        remaining = item["reserva"] - sum(incoming.values())
        finish = item["acabado_asignado"]
        if isinstance(finish, str):
            finish = old["rectificado_y_capa"]["retiro_local_mm"][1]
        margin = remaining - sum(process.values()) - item["saneado_minimo"] - finish
        assert margin >= -1e-12
        assert all(v >= u for v in incoming.values())
        controls.append(
            {
                "zona": item["id"],
                "reserva_nominal_mm": item["reserva"],
                "maximos_variacion_entrada_mm": incoming,
                "cuotas_proceso_no_imputables_al_proveedor_mm": process,
                "reserva_minima_entrada_mm": remaining,
                "maximo_defecto_stock_medido_con_U005_mm": sum(incoming.values()) - u,
                "minimo_stock_medido_con_U005_mm": remaining + u,
                "saneado_minimo_mm": item["saneado_minimo"],
                "acabado_asignado_mm": finish,
                "margen_presupuesto_mm": margin,
                "regla": "Verificar también cada partida y su propia incertidumbre; la suma no permite compensar el incumplimiento de prenúcleo/descentrado. mm normales o radiales según zona; máximos se aplican al valor absoluto en ambos sentidos.",
            }
        )
    aluminium = spec["culata"]["objetivos_propiedades"]
    steel = spec["ciguenal"]["objetivos_propiedades"]
    assert (
        aluminium["Rp02_min_MPa"]
        >= 2 * study["culata_util"]["limite_compresion_elegido_MPa"]
    )
    assert (
        steel["Rp02_min_MPa"]
        >= 2 * 0.62 * study["ciguenal_util"]["limite_Hertz_elegido_MPa"]
    )
    for piece in ["culata", "ciguenal"]:
        for key in ["geometria", "entrega"]:
            path = spec[piece][key]
            hashes[path] = hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()
    script = "scripts/verificar_suministro_preformas.py"
    hashes[script] = hashlib.sha256(_datos_sqlite.read_bytes(ROOT / script)).hexdigest()
    result = {
        "revision": spec["revision"],
        "estado": spec["estado"],
        "controles_reserva": controls,
        "criba_Rp02_culata_MPa": 2
        * study["culata_util"]["limite_compresion_elegido_MPa"],
        "criba_Rp02_ciguenal_MPa": 2
        * 0.62
        * study["ciguenal_util"]["limite_Hertz_elegido_MPa"],
        "limite_cribas": "Objetivos de suministro, no resistencia demostrada de piezas, contacto, fatiga o servicio.",
        "sin_medidas_fisicas": True,
        "suministro_cualificado": False,
        "huellas_sha256": hashes,
    }
    _datos_sqlite.save(ROOT / OUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(
        json.dumps(
            {
                "archivo": OUT,
                "zonas": len(controls),
                "margen_min_mm": min(c["margen_presupuesto_mm"] for c in controls),
                "suministro_cualificado": False,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
