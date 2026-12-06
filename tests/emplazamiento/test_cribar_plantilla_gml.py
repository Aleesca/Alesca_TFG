"""La criba reproduce el encaje Tipo A de Tarancón y el rechazo Tipo A en Escúzar."""

from pathlib import Path

import pytest

pytest.importorskip("shapely", reason="requiere uv run --group geometria")  # noqa: TID251

import cribar_plantilla_gml as criba

GEOMETRIA = Path(__file__).resolve().parents[2] / "data/emplazamiento/geometria"


def test_tarancon_pose_de_sensibilidad_queda_dentro():
    parcela = criba.leer_parcela_gml(GEOMETRIA / "tarancon-i12.gml")
    encaje = criba.pose_dentro(parcela, 244.0, 191.2, 502565.72, 4425044.79, 131.5)
    assert encaje is not None
    assert encaje.holgura_al_lindero_m == pytest.approx(5.69, abs=0.05)


def test_escuzar_no_admite_la_plantilla_tipo_a():
    parcela = criba.leer_parcela_gml(GEOMETRIA / "escuzar-citai-3242103vg3034s.gml")
    assert parcela.referencia == "3242103VG3034S"
    assert criba.buscar_encaje(parcela.poligono, 241.0, 183.2, paso_grados=0.5) is None


def test_busqueda_recupera_tipo_a_en_tarancon():
    parcela = criba.leer_parcela_gml(GEOMETRIA / "tarancon-i12.gml")
    encaje = criba.buscar_encaje(parcela.poligono, 241.0, 183.2, paso_grados=0.5)
    assert encaje is not None
    assert encaje.holgura_al_lindero_m >= 5.0
