from datetime import date

import pytest

from src.__main__ import ejecutar
from src.ree import ErrorFuente


def demanda_falsa(inicio, fin):
    filas = [{"fecha": "2026-01-01", "demanda_mwh": 600_000.0},
             {"fecha": "2026-01-02", "demanda_mwh": 700_000.0}]
    return filas, date(2026, 2, 1)


def meteo_falsa(inicio, fin):
    return [{"fecha": "2026-01-01", "temperatura_c": 8.0},
            {"fecha": "2026-01-02", "temperatura_c": None}]


def meteo_caida(inicio, fin):
    raise ErrorFuente("caída")


def test_genera_los_archivos_y_el_resumen(tmp_path):
    r = ejecutar(date(2026, 1, 1), date(2026, 1, 2), tmp_path, demanda=demanda_falsa, temperaturas=meteo_falsa)
    assert r["demanda"]["aceptados"] == 2
    assert r["temperatura"] == {"leidos": 2, "aceptados": 1, "rechazados": 1, "faltan": ["2026-01-02"]}
    assert {p.name for p in tmp_path.iterdir()} == {"demanda.csv", "temperatura.csv", "rechazados.csv",
                                                    "resumen.json"}


def test_si_una_fuente_falla_no_se_toca_nada(tmp_path):
    (tmp_path / "demanda.csv").write_text("anterior")
    with pytest.raises(ErrorFuente):
        ejecutar(date(2026, 1, 1), date(2026, 1, 2), tmp_path, demanda=demanda_falsa, temperaturas=meteo_caida)
    assert (tmp_path / "demanda.csv").read_text() == "anterior"
