import pytest

from src.meteo import leer_temperaturas
from src.ree import ErrorFuente


def respuesta(por_ciudad):
    return [{"daily": {"time": ["2026-01-01"], "temperature_2m_mean": valores}} for valores in por_ciudad]


def test_media_de_las_ciudades():
    filas = leer_temperaturas(respuesta([[10.0], [20.0], [12.0], [18.0], [15.0]]))
    assert filas == [{"fecha": "2026-01-01", "temperatura_c": 15.0}]


def test_si_falta_una_ciudad_no_hay_media():
    filas = leer_temperaturas(respuesta([[10.0], [None], [12.0], [18.0], [15.0]]))
    assert filas[0]["temperatura_c"] is None


def test_menos_ciudades_de_las_pedidas_lanza_ErrorFuente():
    with pytest.raises(ErrorFuente):
        leer_temperaturas(respuesta([[10.0], [20.0]]))
