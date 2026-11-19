"""Registra requisitos geométricos de estudio de los agujeros de brida."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
GEOMETRIA = (
    ROOT / "data/definicion-piezas/resultados/censo-exterior-ciguenal-fusion.json"
)
DESTINO = ROOT / "data/definicion-piezas/resultados/requisitos-brida-ciguenal.json"


def main():
    """Publica los límites de estudio de los agujeros de brida y la huella geométrica."""
    datos.save(
        DESTINO,
        {
            "alcance": "Hipótesis de estudio para agujeros pasantes sin selección de unión o ajuste de servicio",
            "geometria": GEOMETRIA.relative_to(ROOT).as_posix(),
            "geometria_sha256": datos.digest(GEOMETRIA),
            "temperatura_C": 20,
            "regla": "U es cuota de incertidumbre expandida: intervalo L+U <= medida <= H-U; máximo medida+U <= límite.",
            "criterios": [
                {
                    "id": "diametro",
                    "unidad": "mm",
                    "intervalo": [9.925, 10.075],
                    "U": 0.005,
                },
                {
                    "id": "posicion",
                    "unidad": "mm",
                    "maximo_diametral": 0.2,
                    "U": 0.02,
                    "referencias": "A eje de apoyos extremos; B cara F002; C plano de A y F163",
                    "radio_nominal_mm": 59.5,
                    "paso_grados": 36,
                },
                {"id": "textura_Ra", "unidad": "µm", "maximo": 3.2, "U": 0.3},
            ],
            "fundamento": "Valores elegidos para dimensionar el mecanizado e inspección; no son tolerancias de fabricante, de rosca o de pasador. Sin rebaba visible en ambas bocas tras desbarbado.",
        },
        ensure_ascii=False,
        indent=2,
    )
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
