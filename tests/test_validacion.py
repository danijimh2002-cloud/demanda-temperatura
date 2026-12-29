from datetime import date

from src.validacion import dias_que_faltan, validar


def fila(fecha, v):
    return {"fecha": fecha, "v": v}


def test_vacio_y_fuera_de_rango_se_rechazan_con_motivo():
    ok, mal = validar([fila("2026-01-01", None), fila("2026-01-02", 101), fila("2026-01-03", 100)], "v", (0, 100))
    assert list(ok.fecha) == ["2026-01-03"]
    assert list(mal.motivo) == ["vacio", "fuera_de_rango"]


def test_duplicado_conserva_el_primero():
    ok, mal = validar([fila("2026-01-01", 1), fila("2026-01-01", 2)], "v", (0, 100))
    assert list(ok.v) == [1]
    assert list(mal.motivo) == ["duplicado"]


def test_dia_de_la_actualizacion_es_incompleto():
    ok, mal = validar([fila("2026-12-22", 1), fila("2026-12-23", 1)], "v", (0, 100), limite=date(2026, 12, 23))
    assert list(ok.fecha) == ["2026-12-22"]
    assert list(mal.motivo) == ["dia_incompleto"]


def test_dias_que_faltan():
    faltan = dias_que_faltan(["2026-01-01", "2026-01-03"], date(2026, 1, 1), date(2026, 1, 4))
    assert faltan == ["2026-01-02", "2026-01-04"]
