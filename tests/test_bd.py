"""Pruebas contra un PostgreSQL de verdad. Sin TEST_DATABASE_URL se saltan."""
import os
from datetime import date

import psycopg
import pytest

from src.bd import cargar, consultar, crear_esquema

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="sin TEST_DATABASE_URL")

DEMANDA = [("2025-01-06", 520_000), ("2026-01-05", 800_000), ("2026-01-06", 600_000),
           ("2026-01-07", 700_000), ("2026-01-10", 500_000)]
# El 07-01-2026 no tiene temperatura
TEMPERATURA = [("2025-01-06", 12), ("2026-01-05", 5), ("2026-01-06", 17), ("2026-01-10", 18)]


@pytest.fixture
def conexion():
    """Esquema propio y temporal: no toca los datos cargados."""
    with psycopg.connect(URL, autocommit=True) as con:
        con.execute("DROP SCHEMA IF EXISTS pruebas CASCADE")
        con.execute("CREATE SCHEMA pruebas")
        con.execute("SET search_path TO pruebas")
        crear_esquema(con)
        cargar(con, date(2025, 1, 6), date(2026, 1, 10), DEMANDA, TEMPERATURA)
        yield con
        con.execute("DROP SCHEMA pruebas CASCADE")


def contar(con, tabla):
    return con.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]


def filas(con, nombre):
    columnas, datos = consultar(con, nombre)
    return [dict(zip(columnas, fila)) for fila in datos]


def test_cargar_dos_veces_no_duplica(conexion):
    cargar(conexion, date(2025, 1, 6), date(2026, 1, 10), DEMANDA, TEMPERATURA)
    assert contar(conexion, "dias") == 370
    assert contar(conexion, "demanda") == 5
    assert contar(conexion, "temperatura") == 4


def test_si_la_carga_falla_se_conserva_lo_anterior(conexion):
    with pytest.raises(psycopg.Error):
        cargar(conexion, date(2026, 1, 1), date(2026, 1, 2), DEMANDA, TEMPERATURA)  # fechas fuera del periodo
    assert contar(conexion, "demanda") == 5


def test_consumo_por_tramo_de_temperatura_en_laborables(conexion):
    r = filas(conexion, "01_consumo_por_temperatura")
    assert [(f["tramo"], f["dias"], int(f["media_mwh"]), float(f["pct_sobre_minimo"])) for f in r] == [
        ("menos de 10", 1, 800_000, 53.8), ("10 a 15", 1, 520_000, 0.0), ("15 a 20", 1, 600_000, 15.4)]


def test_media_por_mes(conexion):
    r = filas(conexion, "02_consumo_por_mes")
    assert [(f["mes"], f["dias"], int(f["media_mwh"]), float(f["temperatura_media"])) for f in r] == [
        ("2025-01", 1, 520_000, 12.0), ("2026-01", 4, 650_000, 13.3)]


def test_laborables_frente_a_fin_de_semana(conexion):
    r = filas(conexion, "03_laborables_y_fin_de_semana")
    assert [(f["tipo"], f["dias"], int(f["media_mwh"])) for f in r] == [
        ("laborable", 4, 655_000), ("fin de semana", 1, 500_000)]


def test_dias_de_mayor_consumo(conexion):
    r = filas(conexion, "04_dias_de_mas_consumo")
    assert [str(f["fecha"]) for f in r][:2] == ["2026-01-05", "2026-01-07"]
    assert r[1]["temperatura_c"] is None


def test_comparacion_con_el_ano_anterior(conexion):
    r = filas(conexion, "05_comparacion_interanual")
    assert [(f["mes"], None if f["pct_cambio"] is None else float(f["pct_cambio"])) for f in r] == [
        ("2025-01", None), ("2026-01", 25.0)]
